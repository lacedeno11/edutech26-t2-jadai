const base = ['localhost', '127.0.0.1'].includes(location.hostname)
  ? '/webhook/' : 'https://jadai-edutech.app.n8n.cloud/webhook/';
const sessionKey = 'aula-demo-session';
let sessionId = sessionStorage.getItem(sessionKey);
if (!sessionId) {
  sessionId = crypto.randomUUID();
  sessionStorage.setItem(sessionKey, sessionId);
}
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
  const urlPattern = /(https:\/\/github\.com\/lacedeno11\/edutech26-t2-jadai\/[^\s]+)/g;
  for (const part of text.split(urlPattern)) {
    if (part.startsWith('https://github.com/lacedeno11/edutech26-t2-jadai/')) {
      const link = document.createElement('a');
      link.href = part;
      link.target = '_blank';
      link.rel = 'noopener noreferrer';
      link.textContent = 'Ver ficha profesional';
      item.append(link);
    } else {
      item.append(document.createTextNode(part));
    }
  }
  chat.append(item);
  chat.scrollTop = chat.scrollHeight;
}

async function send(body, audio = false) {
  if (busy) return;
  busy = true;
  profile.disabled = true;
  status.textContent = audio ? 'Escuchando tu nota…' : 'Consultando información escolar…';
  try {
    const response = await fetch(base + (audio ? 'jadai-demo-audio' : 'jadai-demo-texto'), {
      method: 'POST',
      ...(audio ? {body} : {headers: {'Content-Type': 'application/json'}, body: JSON.stringify(body)})
    });
    if (!response.ok) throw new Error('Servicio no disponible');
    const result = await response.json();
    if (!result.texto) throw new Error('Respuesta vacía');
    if (result.transcripcion) bubble(`Entendí: ${result.transcripcion}`);
    bubble(result.texto);
    if (result.imagenDocente && result.imagenDocente.startsWith('https://raw.githubusercontent.com/lacedeno11/edutech26-t2-jadai/')) {
      const image = document.createElement('img');
      image.className = 'teacher-photo';
      image.src = result.imagenDocente;
      image.alt = 'Retrato ilustrado del docente';
      chat.append(image);
      chat.scrollTop = chat.scrollHeight;
    }
  } catch {
    bubble('No pude completar la consulta. Revisa tu conexión y vuelve a intentarlo.');
  } finally {
    busy = false;
    profile.disabled = false;
    status.textContent = '';
  }
}

function sendText(text) {
  if (!text.trim() || busy) return;
  bubble(text, true);
  input.value = '';
  send({perfil: profile.value, sesion: sessionId, pregunta: text});
}

document.querySelector('#form').addEventListener('submit', event => {
  event.preventDefault();
  sendText(input.value);
});
document.querySelectorAll('[data-question]').forEach(button => {
  button.addEventListener('click', () => sendText(button.dataset.question));
});
profile.addEventListener('change', () => {
  sessionId = crypto.randomUUID();
  sessionStorage.setItem(sessionKey, sessionId);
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
    const recordedSession = sessionId;
    profile.disabled = true;
    recorder = new MediaRecorder(stream);
    recorder.ondataavailable = event => { if (event.data.size) chunks.push(event.data); };
    recorder.onstop = () => {
      stream.getTracks().forEach(track => track.stop());
      profile.disabled = false;
      mic.classList.remove('recording');
      mic.setAttribute('aria-label', 'Grabar nota de voz');
      document.querySelector('#hint').textContent = 'Pulsa el micrófono para grabar y vuelve a pulsarlo para enviar.';
      if (!chunks.length || Date.now() - recorder.startedAt < 700 || chunks.reduce((size, chunk) => size + chunk.size, 0) < 1000) {
        status.textContent = 'El audio fue muy corto. Mantén la grabación activa mientras hablas.';
        return;
      }
      const form = new FormData();
      form.append('perfil', recordedProfile);
      form.append('sesion', recordedSession);
      form.append('data', new Blob(chunks, {type: recorder.mimeType}), 'nota.webm');
      const item = document.createElement('div');
      item.className = 'bubble own';
      const audio = document.createElement('audio');
      audio.controls = true;
      audio.src = URL.createObjectURL(new Blob(chunks, {type: recorder.mimeType}));
      item.append(audio);
      chat.append(item);
      chat.scrollTop = chat.scrollHeight;
      send(form, true);
    };
    recorder.start();
    const startTime = Date.now();
    recorder.startedAt = startTime;
    mic.classList.add('recording');
    mic.setAttribute('aria-label', 'Detener y enviar grabación');
    document.querySelector('#hint').textContent = 'Grabando… pulsa de nuevo para enviar.';
  } catch {
    status.textContent = 'No se pudo acceder al micrófono. Comprueba los permisos del navegador.';
  }
});
