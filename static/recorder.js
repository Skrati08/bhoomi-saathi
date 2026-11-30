// Records one caller turn as 16 kHz mono 16-bit WAV, the format Wispr Flow expects.
// Simple voice activity detection ends the turn after a pause, so the caller
// never has to press "stop". The audio goes to our own server, which calls
// Wispr with the API key; the key never reaches the browser.

const TARGET_RATE = 16000;
const SPEECH_RMS = 0.02;      // louder than this counts as speech
const END_SILENCE_MS = 1500;  // pause that ends the turn
const NO_SPEECH_MS = 8000;    // give up if the caller says nothing
const MAX_TURN_MS = 30000;    // hard cap per turn

class TurnRecorder {
  async start({ onSpeechStart } = {}) {
    this.stream = await navigator.mediaDevices.getUserMedia({
      audio: { channelCount: 1, echoCancellation: true, noiseSuppression: true, autoGainControl: true },
    });
    if (this.aborted) {
      this.stream.getTracks().forEach((t) => t.stop());
      return { wav: null, reason: "abort" };
    }
    this.ctx = new (window.AudioContext || window.webkitAudioContext)();
    this.source = this.ctx.createMediaStreamSource(this.stream);
    this.node = this.ctx.createScriptProcessor(4096, 1, 1);
    this.chunks = [];
    this.heardSpeech = false;
    this.startedAt = performance.now();
    this.lastVoiceAt = 0;

    return new Promise((resolve) => {
      this.finish = (reason) => {
        if (!this.node) return;
        this.stopNodes();
        const samples = this.heardSpeech ? downsample(concat(this.chunks), this.ctx.sampleRate, TARGET_RATE) : null;
        this.ctx.close();
        resolve({ wav: samples ? encodeWav(samples, TARGET_RATE) : null, reason });
      };
      this.node.onaudioprocess = (e) => {
        const data = e.inputBuffer.getChannelData(0);
        this.chunks.push(new Float32Array(data));
        const now = performance.now();
        if (rms(data) > SPEECH_RMS) {
          if (!this.heardSpeech && onSpeechStart) onSpeechStart();
          this.heardSpeech = true;
          this.lastVoiceAt = now;
        }
        if (this.heardSpeech && now - this.lastVoiceAt > END_SILENCE_MS) return this.finish("pause");
        if (!this.heardSpeech && now - this.startedAt > NO_SPEECH_MS) return this.finish("silence");
        if (now - this.startedAt > MAX_TURN_MS) return this.finish("max");
      };
      this.source.connect(this.node);
      this.node.connect(this.ctx.destination);
    });
  }

  // Caller tapped the button: end the turn now and keep what was said.
  stop() {
    if (this.finish) this.finish("tap");
  }

  // Throw the audio away (e.g. the call ended).
  abort() {
    this.aborted = true;
    this.heardSpeech = false;
    if (this.finish) this.finish("abort");
  }

  stopNodes() {
    this.node.onaudioprocess = null;
    this.source.disconnect();
    this.node.disconnect();
    this.stream.getTracks().forEach((t) => t.stop());
    this.node = null;
  }
}

function rms(data) {
  let sum = 0;
  for (let i = 0; i < data.length; i++) sum += data[i] * data[i];
  return Math.sqrt(sum / data.length);
}

function concat(chunks) {
  const out = new Float32Array(chunks.reduce((n, c) => n + c.length, 0));
  let offset = 0;
  for (const c of chunks) {
    out.set(c, offset);
    offset += c.length;
  }
  return out;
}

// Average-based downsampling: good enough for speech and avoids aliasing spikes.
function downsample(input, fromRate, toRate) {
  if (fromRate === toRate) return input;
  const ratio = fromRate / toRate;
  const out = new Float32Array(Math.floor(input.length / ratio));
  for (let i = 0; i < out.length; i++) {
    const start = Math.floor(i * ratio);
    const end = Math.min(Math.floor((i + 1) * ratio), input.length);
    let sum = 0;
    for (let j = start; j < end; j++) sum += input[j];
    out[i] = sum / Math.max(1, end - start);
  }
  return out;
}

function encodeWav(samples, rate) {
  const buffer = new ArrayBuffer(44 + samples.length * 2);
  const view = new DataView(buffer);
  const write = (offset, text) => [...text].forEach((ch, i) => view.setUint8(offset + i, ch.charCodeAt(0)));
  write(0, "RIFF");
  view.setUint32(4, 36 + samples.length * 2, true);
  write(8, "WAVE");
  write(12, "fmt ");
  view.setUint32(16, 16, true);       // PCM header size
  view.setUint16(20, 1, true);        // PCM format
  view.setUint16(22, 1, true);        // mono
  view.setUint32(24, rate, true);
  view.setUint32(28, rate * 2, true); // byte rate
  view.setUint16(32, 2, true);        // block align
  view.setUint16(34, 16, true);       // bits per sample
  write(36, "data");
  view.setUint32(40, samples.length * 2, true);
  for (let i = 0; i < samples.length; i++) {
    const s = Math.max(-1, Math.min(1, samples[i]));
    view.setInt16(44 + i * 2, s < 0 ? s * 0x8000 : s * 0x7fff, true);
  }
  return new Blob([buffer], { type: "audio/wav" });
}

window.TurnRecorder = TurnRecorder;
