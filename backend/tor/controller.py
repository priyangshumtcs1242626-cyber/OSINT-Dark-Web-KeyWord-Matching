"""
Tor network controller for circuit management and anonymity
"""

import time
import logging
import random
from typing import Optional, Dict, Any
from stem import Signal
from stem.control import Controller
from stem.util.log import get_logger as get_stem_logger
import socks
import socket
import requests

from backend.config import settings
from backend.utils.logger import setup_logger

logger = setup_logger(__name__)

# Disable verbose Stem logging
get_stem_logger().setLevel(logging.WARNING)


class TorController:
    """
    Manages Tor network connections, circuit renewal, and anonymity features
    """
    
    def __init__(self):
        self.controller: Optional[Controller] = None
        self.socks_host = settings.TOR_SOCKS_HOST
        self.socks_port = settings.TOR_SOCKS_PORT
        self.control_port = settings.TOR_CONTROL_PORT
        self.control_password = settings.TOR_CONTROL_PASSWORD
        self.circuit_renewal_interval = settings.TOR_CIRCUIT_RENEWAL_INTERVAL
        self.last_circuit_renewal = 0
        self._connected = False
        
    def connect(self) -> bool:
        """
        Connect to Tor control port
        
        Returns:
            bool: True if connection successful
        """
        try:
            self.controller = Controller.from_port(
                address=self.socks_host,
                port=self.control_port
            )
            
            self.controller.authenticate(password=self.control_password)
            self._connected = True
            logger.info("Connected to Tor control port successfully")
            
            # Log initial circuit info
            circuit_info = self.get_circuit_info()
            logger.info(f"Initial Tor circuit: {circuit_info}")
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to connect to Tor control port: {e}")
            self._connected = False
            return False
    
    def disconnect(self):
        """Close Tor controller connection"""
        if self.controller:
            self.controller.close()
            self._connected = False
            logger.info("Disconnected from Tor control port")
    
    def is_connected(self) -> bool:
        """Check if connected to Tor"""
        return self._connected and self.controller is not None
    
    def renew_circuit(self, force: bool = False) -> bool:
        """
        Request a new Tor circuit
        
        Args:
            force: Force renewal regardless of interval
            
        Returns:
            bool: True if circuit renewed successfully
        """
        current_time = time.time()
        
        # Check if renewal is needed based on interval
        if not force and (current_time - self.last_circuit_renewal) < self.circuit_renewal_interval:
            logger.debug("Circuit renewal not needed yet")
            return False
        
        try:
            if not self.is_connected():
                logger.warning("Not connected to Tor, attempting to connect")
                if not self.connect():
                    return False
            
            logger.info("Requesting new Tor circuit")
            self.controller.signal(Signal.NEWNYM)
            
            # Wait for circuit to change
            time.sleep(self.controller.get_newnym_wait())
            
            self.last_circuit_renewal = current_time
            
            new_circuit_info = self.get_circuit_info()
            logger.info(f"New Tor circuit established: {new_circuit_info}")
            
            # Verify IP changed
            new_ip = self.get_current_ip()
            if new_ip:
                logger.info(f"New exit IP: {new_ip}")
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to renew Tor circuit: {e}")
            return False
    
    def get_circuit_info(self) -> Dict[str, Any]:
        """
        Get information about current Tor circuit
        
        Returns:
            Dictionary with circuit information
        """
        try:
            if not self.is_connected():
                return {"status": "not_connected"}
            
            circuits = self.controller.get_circuits()
            
            if not circuits:
                return {"status": "no_circuits"}
            
            # Get the most recent built circuit
            active_circuits = [c for c in circuits if c.status == 'BUILT']
            
            if not active_circuits:
                return {"status": "no_active_circuits"}
            
            circuit = active_circuits[-1]
            
            return {
                "status": "active",
                "id": circuit.id,
                "path": [f"{relay[0]}~{relay[1]}" for relay in circuit.path],
                "purpose": circuit.purpose,
                "build_time": circuit.created
            }
            
        except Exception as e:
            logger.error(f"Failed to get circuit info: {e}")
            return {"status": "error", "message": str(e)}
    
    def get_current_ip(self) -> Optional[str]:
        """
        Get current Tor exit IP address
        
        Returns:
            IP address or None
        """
        try:
            session = self.get_session()
            response = session.get('https://api.ipify.org?format=json', timeout=10)
            
            if response.status_code == 200:
                ip = response.json().get('ip')
                return ip
            
            return None
            
        except Exception as e:
            logger.error(f"Failed to get current IP: {e}")
            return None
    
    def get_session(self) -> requests.Session:
        """
        Get requests session configured for Tor
        
        Returns:
            Configured requests.Session
        """
        session = requests.Session()
        
        # Configure SOCKS proxy
        session.proxies = {
            'http': f'socks5h://{self.socks_host}:{self.socks_port}',
            'https': f'socks5h://{self.socks_host}:{self.socks_port}'
        }
        
        # Set random user agent
        session.headers.update({
            'User-Agent': self.get_random_user_agent()
        })
        
        return session
    
    @staticmethod
    def get_random_user_agent() -> str:
        """
        Get a random user agent string
        
        Returns:
            User agent string
        """
        user_agents = [
            'Mozilla/5.0 (Windows NT 10.0; rv:109.0) Gecko/20100101 Firefox/115.0',
            'Mozilla/5.0 (X11; Linux x86_64; rv:109.0) Gecko/20100101 Firefox/115.0',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:109.0) Gecko/20100101 Firefox/115.0',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36',
            'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36',
        ]
        return random.choice(user_agents)
    
    def check_tor_connection(self) -> bool:
        """
        Verify that Tor is working correctly
        
        Returns:
            bool: True if Tor is working
        """
        try:
            session = self.get_session()
            
            # Check Tor status via Tor Project's check page
            response = session.get(
                'https://check.torproject.org/api/ip',
                timeout=15
            )
            
            if response.status_code == 200:
                data = response.json()
                is_tor = data.get('IsTor', False)
                ip = data.get('IP', 'unknown')
                
                if is_tor:
                    logger.info(f"Tor connection verified. Exit IP: {ip}")
                    return True
                else:
                    logger.warning(f"Not connected through Tor. IP: {ip}")
                    return False
            
            return False
            
        except Exception as e:
            logger.error(f"Failed to verify Tor connection: {e}")
            return False
    
    def set_exit_country(self, country_code: str) -> bool:
        """
        Set preferred exit node country
        
        Args:
            country_code: Two-letter country code (e.g., 'US', 'DE')
            
        Returns:
            bool: True if successful
        """
        try:
            if not self.is_connected():
                if not self.connect():
                    return False
            
            self.controller.set_conf('ExitNodes', f'{{{country_code}}}')
            logger.info(f"Set exit country to: {country_code}")
            
            # Renew circuit to apply changes
            return self.renew_circuit(force=True)
            
        except Exception as e:
            logger.error(f"Failed to set exit country: {e}")
            return False
    
    def get_bandwidth_usage(self) -> Dict[str, int]:
        """
        Get Tor bandwidth usage statistics
        
        Returns:
            Dictionary with read/written bytes
        """
        try:
            if not self.is_connected():
                return {"read": 0, "written": 0}
            
            bw_event = self.controller.get_info("traffic/read", "traffic/written")
            
            return {
                "read": int(bw_event.split()[0]),
                "written": int(bw_event.split()[1])
            }
            
        except Exception as e:
            logger.error(f"Failed to get bandwidth usage: {e}")
            return {"read": 0, "written": 0}
    
    def __enter__(self):
        """Context manager entry"""
        self.connect()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.disconnect()


# Global Tor controller instance
_tor_controller: Optional[TorController] = None


def get_tor_controller() -> TorController:
    """
    Get or create global Tor controller instance
    
    Returns:
        TorController instance
    """
    global _tor_controller
    
    if _tor_controller is None:
        _tor_controller = TorController()
        _tor_controller.connect()
    
    return _tor_controller


def renew_tor_circuit():
    """Convenience function to renew Tor circuit"""
    controller = get_tor_controller()
    controller.renew_circuit(force=True)
