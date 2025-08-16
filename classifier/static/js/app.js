(function(){
    const yearEl = document.getElementById('year');
    if (yearEl) yearEl.textContent = new Date().getFullYear();
  
    const how = document.getElementById('how');
    const scrollToHow = document.getElementById('scrollToHow');
    if (scrollToHow && how) {
      scrollToHow.addEventListener('click', (e)=>{ e.preventDefault(); how.scrollIntoView({behavior:'smooth'}); });
    }
  
    const form = document.getElementById('uploadForm');
    const dropzone = document.getElementById('dropzone');
    const fileInput = document.getElementById('fileInput');
    const browseBtn = document.getElementById('browseBtn');
    const preview = document.getElementById('preview');
    const previewImg = document.getElementById('previewImg');
    const uploadProgress = document.getElementById('uploadProgress');
  
    const results = document.getElementById('results');
    const resultLabel = document.getElementById('resultLabel');
    const resultConfidence = document.getElementById('resultConfidence');
    const top3Container = document.getElementById('top3Container');
  
    if (!form) return;
  
    const resetBars = () => { if (uploadProgress) uploadProgress.style.width = '0%'; }
    const showPreview = (file) => {
      const reader = new FileReader();
      reader.onload = e => { previewImg.src = e.target.result; preview.classList.remove('hidden'); };
      reader.readAsDataURL(file);
    };
  
    const handleFiles = (files) => {
      if (!files || !files.length) return;
      const f = files[0];
  
      // Front-end checks
      const okExt = /\.(jpg|jpeg|png|webp)$/i.test(f.name);
      if (!okExt) { alert('Unsupported file type. Use JPG, JPEG, PNG, or WEBP.'); return; }
      if (f.size > 5 * 1024 * 1024) { alert('File too large. Max 5 MB.'); return; }
  
      showPreview(f);
      fileInput.files = files; // bind to form
    };
  
    // Drag & drop UX
    ;['dragenter','dragover'].forEach(evt => {
      dropzone.addEventListener(evt, (e)=>{ e.preventDefault(); e.stopPropagation(); dropzone.classList.add('dragover'); });
    });
    ;['dragleave','drop'].forEach(evt => {
      dropzone.addEventListener(evt, (e)=>{ e.preventDefault(); e.stopPropagation(); dropzone.classList.remove('dragover'); });
    });
    dropzone.addEventListener('drop', (e)=>{ handleFiles(e.dataTransfer.files); });
    dropzone.addEventListener('click', ()=> fileInput.click());
    if (browseBtn) browseBtn.addEventListener('click', ()=> fileInput.click());
    fileInput.addEventListener('change', (e)=> handleFiles(e.target.files));
  
    // Submit -> use JSON API if JS available
    form.addEventListener('submit', async (e)=>{
      // Progressive enhancement: if no file, let normal submit happen
      if (!fileInput.files || !fileInput.files.length) return; // let backend validate
  
      e.preventDefault();
      resetBars();
      if (uploadProgress) uploadProgress.style.width = '30%';
  
      const fd = new FormData();
      fd.append('image', fileInput.files[0]);
  
      try {
        const res = await fetch('/api/predict', { method: 'POST', body: fd });
        if (!res.ok) throw new Error(await res.text());
        const data = await res.json();
  
        if (uploadProgress) uploadProgress.style.width = '100%';
  
        // Render results
        if (resultLabel) resultLabel.textContent = data.label;
        if (resultConfidence) resultConfidence.textContent = `Confidence: ${data.confidence}%`;
  
        if (top3Container) {
          top3Container.innerHTML = '';
          data.top3.forEach(item => {
            const row = document.createElement('div');
            row.className = 'bar';
            row.innerHTML = `
              <span class="bar-label">${item.label}</span>
              <div class="progress"><div class="progress-bar" style="width:0%"></div></div>
              <span class="bar-value">${item.confidence.toFixed(2)}%</span>`;
            top3Container.appendChild(row);
            // animate
            requestAnimationFrame(()=> {
              const bar = row.querySelector('.progress-bar');
              bar.style.width = item.confidence + '%';
            });
          });
        }
  
        results.classList.remove('hidden');
        results.scrollIntoView({behavior:'smooth'});
      } catch (err) {
        alert('Prediction failed: ' + err.message);
      }
    });
  })();
  