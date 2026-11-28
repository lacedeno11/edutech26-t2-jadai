const base = 'https://jadai-edutech.app.n8n.cloud/webhook/';
const chat = document.querySelector('#chat');
const input = document.querySelector('#mensaje');
const profile = document.querySelector('#perfil');
const status = document.querySelector('#status');
const mic = document.querySelector('#microfono');
let recorder;
let chunks = [];
let busy = false;

function bubble(text, own = false) {
  const item = document.createElement('div');
  item.className = `bubble ${own ? 'own' : 'bot'}`;
  item.textContent = text;
  chat.append(item);
  chat.scrollTop = chat.scrollHeight;
}

async function send(body, audio = false) {
  if (busy) return;
  busy = true;
  status.textContent = audio ? 'Escuchando tu nota…' : 'Consultando información escolar…';
  try {
    const response = await fetch(base + (audio ? 'jadai-demo-audio' : 'jadai-demo-texto'), {
      method: 'POST',
      ...(audio ? {body} : {headers: {'Content-Type': 'application/json'}, body: JSON.stringify(body)})
    });
    if (!response.ok) throw new Error('Servicio no disponible');
    const result = await response.json();
    if (!result.texto) throw new Error('Respuesta vacía');
    bubble(result.texto);
  } catch {
    bubble('No pude completar la consulta. Revisa tu conexión y vuelve a intentarlo.');
  } finally {
    busy = false;
    status.textContent = '';
  }
}

function sendText(text) {
  if (!text.trim() || busy) return;
  bubble(text, true);
  input.value = '';
  send({perfil: profile.value, pregunta: text});
}

document.querySelector('#form').addEventListener('submit', event => {
  event.preventDefault();
  sendText(input.value);
});
document.querySelectorAll('[data-question]').forEach(button => {
  button.addEventListener('click', () => sendText(button.dataset.question));
});
profile.addEventListener('change', () => {
  chat.replaceChildren();
  bubble(`Hola, puedes consultar la información de ${profile.value === 'jaime' ? 'Jaime' : 'Martín'}.`);
});
mic.addEventListener('click', async () => {
  if (busy) return;
  if (recorder && recorder.state === 'recording') {
    recorder.stop();
    return;
  }
  try {
    if (!navigator.mediaDevices || !window.MediaRecorder) throw new Error('unsupported');
    const stream = await navigator.mediaDevices.getUserMedia({audio: true});
    chunks = [];
    const recordedProfile = profile.value;
    recorder = new MediaRecorder(stream);
    recorder.ondataavailable = event => { if (event.data.size) chunks.push(event.data); };
    recorder.onstop = () => {
      stream.getTracks().forEach(track => track.stop());
      mic.classList.remove('recording');
      mic.setAttribute('aria-label', 'Grabar nota de voz');
      document.querySelector('#hint').textContent = 'Pulsa el micrófono para grabar y vuelve a pulsarlo para enviar.';
      if (!chunks.length) { status.textContent = 'No se grabó audio. Inténtalo de nuevo.'; return; }
      const form = new FormData();
      form.append('perfil', recordedProfile);
      form.append('data', new Blob(chunks, {type: recorder.mimeType}), 'nota.webm');
      bubble('🎙 Nota de voz', true);
      send(form, true);
    };
    recorder.start();
    mic.classList.add('recording');
    mic.setAttribute('aria-label', 'Detener y enviar grabación');
    document.querySelector('#hint').textContent = 'Grabando… pulsa de nuevo para enviar.';
  } catch {
    status.textContent = 'No se pudo acceder al micrófono. Comprueba los permisos del navegador.';
  }
});
