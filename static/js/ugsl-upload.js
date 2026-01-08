document.addEventListener('DOMContentLoaded', function () {
  const form = document.getElementById('upload-form');
  const progressWrap = document.getElementById('upload-progress');
  const progressBar = document.getElementById('upload-progress-bar');
  const resultDiv = document.getElementById('upload-result');
  const uploadBtn = document.getElementById('upload-btn');

  form.addEventListener('submit', function (e) {
    e.preventDefault();
    const fileInput = document.getElementById('file');
    if (!fileInput.files.length) {
      alert('Please choose a file to upload');
      return;
    }
    const fd = new FormData();
    fd.append('file', fileInput.files[0]);
    fd.append('media_type', document.getElementById('media_type').value);
    fd.append('sign_id', document.getElementById('sign').value || '');

    uploadBtn.disabled = true;
    progressWrap.style.display = 'block';
    progressBar.style.width = '0%';
    progressBar.textContent = '0%';
    resultDiv.innerHTML = '';

    const xhr = new XMLHttpRequest();
    xhr.open('POST', '/api/uploads', true);

    // CSRF token: if you use Flask-WTF, include token header here.
    // const token = document.querySelector('meta[name=csrf-token]')?.getAttribute('content');
    // if (token) xhr.setRequestHeader('X-CSRFToken', token);

    xhr.upload.onprogress = function (evt) {
      if (evt.lengthComputable) {
        const percent = Math.round((evt.loaded / evt.total) * 100);
        progressBar.style.width = percent + '%';
        progressBar.textContent = percent + '%';
      }
    };

    xhr.onload = function () {
      uploadBtn.disabled = false;
      if (xhr.status >= 200 && xhr.status < 300) {
        const resp = JSON.parse(xhr.responseText);
        resultDiv.innerHTML = `<div class="alert alert-success">Upload complete. <a href="/media/${resp.id}">View media</a></div>`;
      } else {
        resultDiv.innerHTML = `<div class="alert alert-danger">Upload failed: ${xhr.responseText}</div>`;
      }
    };

    xhr.onerror = function () {
      uploadBtn.disabled = false;
      resultDiv.innerHTML = `<div class="alert alert-danger">Network error during upload.</div>`;
    };

    xhr.send(fd);
  });
});