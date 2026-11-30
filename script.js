const input = document.querySelector('#file-input');
const dropzone = document.querySelector('#dropzone');
const analyzeButton = document.querySelector('#analyze-button');
const previewState = document.querySelector('#preview-state');
const previewImage = document.querySelector('#preview-image');
const previewName = document.querySelector('#preview-name');
const emptyState = document.querySelector('#empty-state');
const analysisCopy = document.querySelector('#analysis-copy');
let selectedFile = null;
let productType = 'cosmétique';

document.querySelectorAll('.type-option').forEach(button => button.addEventListener('click', () => {
  document.querySelectorAll('.type-option').forEach(option => option.classList.remove('selected'));
  button.classList.add('selected');
  productType = button.dataset.type;
}));

function useFile(file) {
  if (!file || !file.type.startsWith('image/')) return;
  if (file.size > 10 * 1024 * 1024) {
    dropzone.querySelector('b').textContent = 'Cette image dépasse 10 Mo';
    return;
  }
  selectedFile = file;
  previewImage.src = URL.createObjectURL(file);
  previewName.textContent = file.name;
  emptyState.classList.add('hidden');
  previewState.classList.remove('hidden');
}

input.addEventListener('change', () => useFile(input.files[0]));
['dragenter', 'dragover'].forEach(event => dropzone.addEventListener(event, e => { e.preventDefault(); dropzone.classList.add('dragging'); }));
['dragleave', 'drop'].forEach(event => dropzone.addEventListener(event, e => { e.preventDefault(); dropzone.classList.remove('dragging'); }));
dropzone.addEventListener('drop', e => useFile(e.dataTransfer.files[0]));

function showResult(data, title) {
  previewState.classList.remove('hidden');
  previewImage.classList.toggle('hidden', !selectedFile);
  const matches = data.matches || [];
  const products = data.products || [];
  analysisCopy.innerHTML = `<h3>${title}</h3>` + (products.length
    ? products.map(product => `<p><b>${escapeHtml(product.name || 'Produit')}</b><br>${escapeHtml(product.brands || '')}<br>${escapeHtml(product.ingredients || 'Composition non renseignée')}</p>`).join('')
    : matches.length
      ? `<ul>${matches.map(item => `<li><b>${escapeHtml(item.name)}</b> — ${escapeHtml(item.description)} <a href="${escapeHtml(item.source_url)}" target="_blank" rel="noopener">Source ↗</a></li>`).join('')}</ul>`
      : '<p>Aucun résultat dans le référentiel actuel. Essayez un autre nom (ex. Glycerin, cotton, polyester).</p>') + (data.note ? `<p class="api-note">${escapeHtml(data.note)}</p>` : '');
  analysisCopy.classList.remove('hidden');
}

function escapeHtml(value) {
  return String(value).replace(/[&<>"']/g, character => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[character]));
}

analyzeButton.addEventListener('click', async () => {
  const labelText = document.querySelector('#label-text').value.trim();
  if (!labelText) {
    analysisCopy.innerHTML = '<p>Saisissez un ingrédient ou une fibre à rechercher dans la base.</p>';
    analysisCopy.classList.remove('hidden');
    return;
  }
  analyzeButton.disabled = true;
  analyzeButton.firstChild.textContent = 'Recherche… ';
  try {
    const response = await fetch('/api/search', {method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({category:productType, text:labelText})});
    const data = await response.json();
    showResult(data, 'Résultats du référentiel');
  } catch {
    showResult({matches:[],note:'Impossible de joindre le serveur Python. Lancez l’application avec python app.py.'}, 'Serveur indisponible');
  } finally {
    analyzeButton.disabled = false;
    analyzeButton.firstChild.textContent = 'Rechercher dans la base ';
  }
});

document.querySelector('#barcode-button').addEventListener('click', async () => {
  const barcode = document.querySelector('#barcode').value.trim();
  if (!barcode) return;
  const button = document.querySelector('#barcode-button');
  button.disabled = true;
  try {
    const response = await fetch(`/api/beauty/${encodeURIComponent(barcode)}`);
    const data = await response.json();
    showResult(data, data.error ? 'Recherche Open Beauty Facts' : 'Fiche Open Beauty Facts');
  } catch {
    showResult({products:[],note:'Open Beauty Facts est momentanément inaccessible.'}, 'Recherche indisponible');
  } finally { button.disabled = false; }
});
