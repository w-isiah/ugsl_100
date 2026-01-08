document.addEventListener('DOMContentLoaded', function () {
  const player = document.getElementById('media-player');
  const setStartBtn = document.getElementById('set-start');
  const setEndBtn = document.getElementById('set-end');
  const startInput = document.getElementById('start-time');
  const endInput = document.getElementById('end-time');
  const addBtn = document.getElementById('add-annotation');
  const labelInput = document.getElementById('label-text');
  const list = document.getElementById('annotations-list');

  function formatTime(t) {
    return Math.round(t * 100) / 100;
  }

  setStartBtn?.addEventListener('click', () => {
    if (!player) return;
    startInput.value = formatTime(player.currentTime);
  });

  setEndBtn?.addEventListener('click', () => {
    if (!player) return;
    endInput.value = formatTime(player.currentTime);
  });

  addBtn?.addEventListener('click', async () => {
    const payload = {
      label: labelInput.value || '',
      start_time: startInput.value ? parseFloat(startInput.value) : null,
      end_time: endInput.value ? parseFloat(endInput.value) : null,
      annotator_id: null
    };

    addBtn.disabled = true;
    try {
      const res = await fetch(`/api/media/${MEDIA_ID}/annotations`, {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify(payload)
      });
      if (!res.ok) throw new Error(await res.text());
      const ann = await res.json();
      // prepend new annotation to list
      const li = document.createElement('li');
      li.className = 'list-group-item';
      li.innerHTML = `<strong>${ann.label}</strong> ${ann.start_time!==null ? `— ${ann.start_time}s to ${ann.end_time}s` : ''} <span class="float-right text-muted">${ann.created_at}</span>`;
      if (list.querySelector('.text-muted')) list.innerHTML = ''; // remove "no annotations" placeholder
      list.insertBefore(li, list.firstChild);
      // clear fields
      labelInput.value = '';
      startInput.value = '';
      endInput.value = '';
    } catch (err) {
      alert('Error saving annotation: ' + err.message);
    } finally {
      addBtn.disabled = false;
    }
  });
});