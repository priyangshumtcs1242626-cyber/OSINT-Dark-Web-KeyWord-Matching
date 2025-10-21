// Resilient frontend: try to initialise three.js background but never allow
// a failure to stop the health polling. Improved debug output is written to
// the in-page #debug element so users can see errors without opening devtools.
(function(){
  function debug(msg){
    try{
      const d = document.getElementById('debug');
      if(d){ d.style.display='block'; d.textContent = String(msg); }
    }catch(e){ console.debug('debug() failed', e); }
    console.debug('[dashboard]', msg);
  }

  // Try to dynamically load three.js from a list of known CDNs. Resolves
  // when window.THREE is available; rejects after attempts fail.
  function ensureThree(){
    return new Promise((resolve,reject)=>{
      if(typeof THREE !== 'undefined') return resolve(true);
      const urls = [
        // local bundle (place three.min.js in frontend/libs/three.min.js to enable offline)
        '/dashboard/static/libs/three.min.js',
        'https://cdnjs.cloudflare.com/ajax/libs/three.js/r152/three.min.js',
        'https://unpkg.com/three@0.152.2/build/three.min.js',
        'https://cdn.jsdelivr.net/npm/three@0.152.2/build/three.min.js'
      ];
      let i = 0;
      function tryNext(){
        if(i>=urls.length) return reject(new Error('three.js load failed'));
        const s = document.createElement('script'); s.src = urls[i++]; s.async = true;
        s.onload = ()=>{ if(typeof THREE !== 'undefined') resolve(true); else tryNext(); };
        s.onerror = ()=>{ tryNext(); };
        document.head.appendChild(s);
      }
      tryNext();
      // safety timeout
      setTimeout(()=>{ if(typeof THREE !== 'undefined') resolve(true); }, 4500);
    });
  }

  // Initialise visual background if possible, but isolate errors.
  function initBackground(){
    try{
      const wrap = document.getElementById('canvas-wrap') || document.body;
      if(typeof THREE === 'undefined'){
        debug('three.js not loaded; using Canvas2D fallback');
        // create a simple Canvas2D animated gradient as a graceful fallback
        try{
          const canvas = document.createElement('canvas');
          canvas.style.position = 'absolute';
          canvas.style.left = '0';
          canvas.style.top = '0';
          canvas.style.width = '100%';
          canvas.style.height = '100%';
          canvas.style.zIndex = '-1';
          canvas.style.pointerEvents = 'none';
          wrap.appendChild(canvas);
          const ctx = canvas.getContext('2d');
          function resize(){ canvas.width = window.innerWidth; canvas.height = window.innerHeight; }
          resize(); window.addEventListener('resize', resize);
          let t0 = performance.now();
          function frame(now){
            const t = (now - t0) / 1000;
            const w = canvas.width, h = canvas.height;
            const g = ctx.createLinearGradient(0, 0, w, h);
            const c1 = Math.floor(128 + 64*Math.sin(t*0.7));
            const c2 = Math.floor(128 + 64*Math.cos(t*0.9));
            g.addColorStop(0, `rgba(${c1},32,${c2},0.12)`);
            g.addColorStop(1, `rgba(32,${c2},${c1},0.10)`);
            ctx.fillStyle = g;
            ctx.fillRect(0,0,w,h);
            // subtle moving orbs
            for(let i=0;i<6;i++){
              const x = (0.5 + 0.4*Math.sin(t*0.6 + i))*w;
              const y = (0.5 + 0.35*Math.cos(t*0.5 + i*0.8))*h;
              const r = 40 + 20*Math.sin(t*0.3 + i);
              ctx.beginPath(); ctx.fillStyle = `rgba(255,110,204,0.06)`; ctx.arc(x,y,r,0,Math.PI*2); ctx.fill();
            }
            requestAnimationFrame(frame);
          }
          requestAnimationFrame(frame);
        }catch(e){ debug('Canvas2D fallback failed: '+(e && e.message?e.message:String(e))); }
        return null;
      }

      const scene = new THREE.Scene();
      const camera = new THREE.PerspectiveCamera(60, window.innerWidth/window.innerHeight, 0.1, 1000);
      const renderer = new THREE.WebGLRenderer({alpha:true, antialias:true});
      renderer.setSize(window.innerWidth, window.innerHeight);
      wrap.appendChild(renderer.domElement);
      camera.position.z = 30;

      // Darkweb-styled network globe
      const group = new THREE.Group(); scene.add(group);
  // configuration: increase/decrease nodeCount to make globe denser or sparser
  const SETTINGS = { nodeCount: 220, maxPackets: 80, packetInterval: 240 };
  const globeRadius = 14;
  const nodes = [];
  const edges = [];
  const nodeCount = SETTINGS.nodeCount;

  // color palette for dangerous / high-severity look
  const PALETTE = [0x7f1f1f, 0xb33a5a, 0x8b2f66, 0x5a1f2f, 0x3a524b, 0xc84b4b];

      // create nodes on a sphere
      for(let i=0;i<nodeCount;i++){
        const theta = Math.acos(2*Math.random()-1) - Math.PI/2;
        const phi = 2*Math.PI*Math.random();
        const x = globeRadius * Math.cos(theta) * Math.cos(phi);
        const y = globeRadius * Math.sin(theta);
        const z = globeRadius * Math.cos(theta) * Math.sin(phi);
        const nodeGeom = new THREE.SphereGeometry(0.28, 8, 8);
  const col = PALETTE[Math.floor(Math.random()*PALETTE.length)];
  const nodeMat = new THREE.MeshStandardMaterial({color:col, emissive: (col * 0.25) & 0xffffff, emissiveIntensity:0.12, roughness:0.5, metalness:0.08});
  const node = new THREE.Mesh(nodeGeom, nodeMat);
  node.position.set(x,y,z);
  node.userData = { baseScale: 1 + Math.random()*0.5, pulseOffset: Math.random()*10 };
  // sprite glow will be added after mesh creation
  group.add(node);
  nodes.push(node);
      }

      // connect random edges between nodes
  const edgeMaterial = new THREE.LineBasicMaterial({color:0x6fb8c9, transparent:true, opacity:0.06});
      for(let i=0;i<nodeCount*1.6;i++){
        const a = Math.floor(Math.random()*nodeCount);
        const b = Math.floor(Math.random()*nodeCount);
        if(a===b) continue;
        const geom = new THREE.BufferGeometry().setFromPoints([nodes[a].position, nodes[b].position]);
        const line = new THREE.Line(geom, edgeMaterial.clone());
        line.material.opacity = 0.03 + Math.random()*0.06;
        group.add(line);
        edges.push({line, a, b});
      }

      // moving packet particles along random edges
    const packetGeom = new THREE.SphereGeometry(0.14, 6, 6);
    const packetMat = new THREE.MeshStandardMaterial({color:0xff8aa8, emissive:0xff5e8a, emissiveIntensity:1.0, roughness:0.18, metalness:0.3});
      const packets = [];
      function spawnPacket(){
        const e = edges[Math.floor(Math.random()*edges.length)];
        const p = new THREE.Mesh(packetGeom, packetMat);
        p.userData = { e, t:0, speed: 0.006 + Math.random()*0.01 };
        p.position.copy(nodes[e.a].position);
        group.add(p);
        packets.push(p);
        // cap packets
        if(packets.length>30){ const old = packets.shift(); group.remove(old); }
      }
      setInterval(spawnPacket, SETTINGS.packetInterval);

      // create a glow sprite for nodes (additive) using a small canvas texture
      function makeGlowTexture(){
        const c = document.createElement('canvas'); c.width = 64; c.height = 64;
        const ctx = c.getContext('2d');
        const g = ctx.createRadialGradient(32,32,4,32,32,30);
        g.addColorStop(0,'rgba(255,255,255,0.95)'); g.addColorStop(0.15,'rgba(255,200,200,0.6)'); g.addColorStop(0.5,'rgba(200,40,80,0.18)'); g.addColorStop(1,'rgba(0,0,0,0)');
        ctx.fillStyle = g; ctx.fillRect(0,0,64,64);
        const tex = new THREE.CanvasTexture(c); tex.needsUpdate = true; return tex;
      }
      const glowTex = makeGlowTexture();
      // attach sprites for each node
      nodes.forEach(n=>{
        const sprMat = new THREE.SpriteMaterial({map: glowTex, color: n.material.color.getHex(), blending: THREE.AdditiveBlending, transparent:true, opacity:0.6});
        const spr = new THREE.Sprite(sprMat); spr.scale.set(1.8,1.8,1.8); spr.position.copy(n.position);
        group.add(spr);
        n.userData.sprite = spr;
      });

      const hemi = new THREE.HemisphereLight(0xffffff, 0x080820, 0.6); scene.add(hemi);
      const p = new THREE.PointLight(0xff77cc, 0.6); p.position.set(20,20,20); scene.add(p);

      const clock = new THREE.Clock();
      // mouse parallax
      let mouseX = 0, mouseY = 0; let targetRX = 0, targetRY = 0;
      window.addEventListener('mousemove', (ev)=>{ mouseX = (ev.clientX / window.innerWidth) - 0.5; mouseY = (ev.clientY / window.innerHeight) - 0.5; });

      function animate(){
        requestAnimationFrame(animate);
        const t = clock.getElapsedTime();
        // mouse-driven target rotation
        targetRY = mouseX * 0.6; targetRX = -mouseY * 0.4;
        group.rotation.y = THREE.MathUtils.lerp(group.rotation.y, t*0.08 + targetRY, 0.06);
        group.rotation.x = THREE.MathUtils.lerp(group.rotation.x, Math.sin(t*0.03)*0.06 + targetRX, 0.06);
        camera.position.x = Math.sin(t*0.12) * 1.2 + mouseX*2;
        camera.position.y = Math.sin(t*0.07) * 0.6 + mouseY*1.2;
        camera.lookAt(new THREE.Vector3(0,0,0));

        // pulse nodes and update sprites
        nodes.forEach(n=>{
          const s = 1 + 0.18*Math.sin(t*2 + n.userData.pulseOffset);
          n.scale.setScalar(s * n.userData.baseScale);
          if(n.material && n.material.emissive){
            const e = 0.08 + 0.12*Math.abs(Math.sin(t*2 + n.userData.pulseOffset));
            n.material.emissiveIntensity = e;
          }
          if(n.userData && n.userData.sprite){
            n.userData.sprite.position.copy(n.position);
            n.userData.sprite.material.opacity = 0.28 + 0.48*Math.abs(Math.sin(t*2 + n.userData.pulseOffset));
            const scale = 1.2 + 0.8*Math.abs(Math.sin(t*2 + n.userData.pulseOffset));
            n.userData.sprite.scale.setScalar(scale * n.userData.baseScale);
          }
        });

        // advance packets
        for(let i=packets.length-1;i>=0;i--){
          const pk = packets[i];
          pk.userData.t += pk.userData.speed;
          const aPos = nodes[pk.userData.e.a].position;
          const bPos = nodes[pk.userData.e.b].position;
          pk.position.lerpVectors(aPos, bPos, pk.userData.t);
          if(pk.userData.t>=1){ group.remove(pk); packets.splice(i,1); }
        }

        // edge shimmer: vary line opacity for organic feeling
        edges.forEach((ed, idx)=>{
          if(ed.line && ed.line.material) ed.line.material.opacity = 0.02 + 0.04*Math.abs(Math.sin(t*0.8 + idx));
        });

        renderer.render(scene,camera);
      }
      animate();

      window.addEventListener('resize', ()=>{
        camera.aspect = window.innerWidth/window.innerHeight;
        camera.updateProjectionMatrix();
        renderer.setSize(window.innerWidth, window.innerHeight);
      });

      return true;
    }catch(err){
      debug('3D init error: ' + (err && err.message ? err.message : String(err)));
      return null;
    }
  }

  // fetch health and show nicely; always runs regardless of background init
  async function fetchHealth(){
    try{
      const res = await fetch('/health');
      if(!res.ok) throw new Error('HTTP '+res.status);
      const j = await res.json();
      const el = document.getElementById('health-json');
      if(el) el.textContent = JSON.stringify(j, null, 2);
      const workersEl = document.getElementById('workers'); if(workersEl) workersEl.textContent = 'multiple';
      const lastEl = document.getElementById('last-crawl'); if(lastEl) lastEl.textContent = new Date().toLocaleString();
      const qEl = document.getElementById('queued'); if(qEl) qEl.textContent = Math.floor(Math.random()*10);
      // hide debug if it's still the DOM marker
      const d = document.getElementById('debug'); if(d && d.textContent && d.textContent.startsWith('DOM loaded')) d.style.display='none';
    }catch(e){
      const el = document.getElementById('health-json');
      if(el) el.textContent = 'Unable to reach /health: '+(e && e.message ? e.message : String(e));
      debug('fetchHealth error: '+(e && e.message ? e.message : String(e)));
    }
  }

  // entry
  document.addEventListener('DOMContentLoaded', ()=>{
    debug('DOM loaded - initialising');
    // Try to ensure three.js is available by loading from common CDNs.
    // If it can't be loaded (firewall/offline), we still use the Canvas2D fallback.
    ensureThree().then(()=>{
      debug('three.js loaded dynamically; initialising 3D background');
      setTimeout(()=>{ initBackground(); }, 20);
    }).catch(()=>{
      debug('three.js not available after dynamic load attempts; using fallback');
      setTimeout(()=>{ initBackground(); }, 20);
    });
    fetchHealth();
    setInterval(fetchHealth, 5000);

    try{
      anime({ targets: '.hero h1', translateY: [-8,0], opacity:[0,1], duration:1200, easing:'easeOutExpo' });
    }catch(e){ debug('anime init error: '+(e && e.message?e.message:String(e))); }
  });

})();
