"""
Efficient multi-pattern matching using Aho-Corasick algorithm
"""

import re
import ahocorasick
from typing import List, Dict, Any, Set
from dataclasses import dataclass

from backend.utils.logger import setup_logger

logger = setup_logger(__name__)


@dataclass
class PatternMatch:
    """Represents a pattern match"""
    pattern: str
    pattern_type: str  # keyword, regex, wildcard
    match_text: str
    start_pos: int
    end_pos: int
    context: str  # Surrounding text


class PatternMatcher:
    """
    High-performance pattern matching for watchlists
    """
    
    def __init__(self):
        self.automaton = ahocorasick.Automaton()
        self.regex_patterns: List[re.Pattern] = []
        self.wildcard_patterns: List[str] = []
        self.pattern_metadata: Dict[str, Dict] = {}
        self._compiled = False
    
    def add_keyword(self, keyword: str, pattern_id: int, case_sensitive: bool = False):
        """
        Add exact keyword pattern
        
        Args:
            keyword: Keyword to match
            pattern_id: Unique pattern identifier
            case_sensitive: Case-sensitive matching
        """
        search_term = keyword if case_sensitive else keyword.lower()
        
        self.automaton.add_word(search_term, (pattern_id, 'keyword', keyword))
        self.pattern_metadata[str(pattern_id)] = {
            'type': 'keyword',
            'value': keyword,
            'case_sensitive': case_sensitive
        }
        
        self._compiled = False
    
    def add_regex(self, pattern: str, pattern_id: int, case_sensitive: bool = False):
        """
        Add regex pattern
        
        Args:
            pattern: Regex pattern string
            pattern_id: Unique pattern identifier
            case_sensitive: Case-sensitive matching
        """
        flags = 0 if case_sensitive else re.IGNORECASE
        
        try:
            compiled_pattern = re.compile(pattern, flags)
            self.regex_patterns.append((pattern_id, compiled_pattern, pattern))
            
            self.pattern_metadata[str(pattern_id)] = {
                'type': 'regex',
                'value': pattern,
                'case_sensitive': case_sensitive
            }
        except re.error as e:
            logger.error(f"Invalid regex pattern '{pattern}': {e}")
    
    def add_wildcard(self, pattern: str, pattern_id: int, case_sensitive: bool = False):
        """
        Add wildcard pattern (* and ?)
        
        Args:
            pattern: Wildcard pattern
            pattern_id: Unique pattern identifier
            case_sensitive: Case-sensitive matching
        """
        # Convert wildcard to regex
        regex_pattern = pattern.replace('*', '.*').replace('?', '.')
        regex_pattern = f'^{regex_pattern}$'
        
        self.add_regex(regex_pattern, pattern_id, case_sensitive)
        
        self.pattern_metadata[str(pattern_id)]['type'] = 'wildcard'
        self.pattern_metadata[str(pattern_id)]['original'] = pattern
    
    def compile(self):
        """Compile the automaton for efficient matching"""
        if not self._compiled:
            self.automaton.make_automaton()
            self._compiled = True
            logger.info(f"Pattern matcher compiled with {len(self.pattern_metadata)} patterns")
    
    def match(self, text: str, context_length: int = 100) -> List[PatternMatch]:
        """
        Find all pattern matches in text
        
        Args:
            text: Text to search
            context_length: Characters of context around match
            
        Returns:
            List of PatternMatch objects
        """
        if not self._compiled:
            self.compile()
        
        matches: List[PatternMatch] = []
        seen_positions: Set[tuple] = set()
        
        # Keyword matching with Aho-Corasick
        search_text = text.lower() if self.automaton else text
        
        for end_pos, (pattern_id, pattern_type, original_pattern) in self.automaton.iter(search_text):
            start_pos = end_pos - len(original_pattern) + 1
            
            # Avoid duplicate matches at same position
            if (start_pos, end_pos) in seen_positions:
                continue
            
            seen_positions.add((start_pos, end_pos))
            
            match_text = text[start_pos:end_pos + 1]
            context = self._extract_context(text, start_pos, end_pos, context_length)
            
            matches.append(PatternMatch(
                pattern=original_pattern,
                pattern_type='keyword',
                match_text=match_text,
                start_pos=start_pos,
                end_pos=end_pos,
                context=context
            ))
        
        # Regex pattern matching
        for pattern_id, compiled_regex, pattern_str in self.regex_patterns:
            for match in compiled_regex.finditer(text):
                start_pos = match.start()
                end_pos = match.end() - 1
                
                if (start_pos, end_pos) in seen_positions:
                    continue
                
                seen_positions.add((start_pos, end_pos))
                
                match_text = match.group(0)
                context = self._extract_context(text, start_pos, end_pos, context_length)
                
                pattern_type = self.pattern_metadata.get(str(pattern_id), {}).get('type', 'regex')
                
                matches.append(PatternMatch(
                    pattern=pattern_str,
                    pattern_type=pattern_type,
                    match_text=match_text,
                    start_pos=start_pos,
                    end_pos=end_pos,
                    context=context
                ))
        
        logger.info(f"Found {len(matches)} pattern matches")
        return matches
    
    def _extract_context(self, text: str, start: int, end: int, length: int) -> str:
        """
        Extract context around a match
        
        Args:
            text: Full text
            start: Match start position
            end: Match end position
            length: Context length on each side
            
        Returns:
            Context string
        """
        context_start = max(0, start - length)
        context_end = min(len(text), end + length + 1)
        
        context = text[context_start:context_end]
        
        # Add ellipsis if truncated
        if context_start > 0:
            context = '...' + context
        if context_end < len(text):
            context = context + '...'
        
        return context
    
    def clear(self):
        """Clear all patterns"""
        self.automaton = ahocorasick.Automaton()
        self.regex_patterns = []
        self.wildcard_patterns = []
        self.pattern_metadata = {}
        self._compiled = False


def match_patterns(text: str, patterns: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Convenience function to match patterns in text
    
    Args:
        text: Text to search
        patterns: List of pattern dictionaries with 'type' and 'value' keys
        
    Returns:
        List of match dictionaries
    """
    matcher = PatternMatcher()
    
    for i, pattern in enumerate(patterns):
        pattern_type = pattern.get('type', 'keyword')
        pattern_value = pattern.get('value', '')
        case_sensitive = pattern.get('case_sensitive', False)
        
        if pattern_type == 'keyword':
            matcher.add_keyword(pattern_value, i, case_sensitive)
        elif pattern_type == 'regex':
            matcher.add_regex(pattern_value, i, case_sensitive)
        elif pattern_type == 'wildcard':
            matcher.add_wildcard(pattern_value, i, case_sensitive)
    
    matcher.compile()
    matches = matcher.match(text)
    
    # Convert to dictionaries
    return [
        {
            'pattern': m.pattern,
            'pattern_type': m.pattern_type,
            'match_text': m.match_text,
            'start_pos': m.start_pos,
            'end_pos': m.end_pos,
            'context': m.context
        }
        for m in matches
    ]
