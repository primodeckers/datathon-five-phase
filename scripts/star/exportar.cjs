// Exportação offline da prévia aprovada. O relógio é o número do quadro.
const { chromium } = require("playwright-core");
const { execFileSync } = require("node:child_process");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const { pathToFileURL } = require("node:url");

const fps = 30;
const frames = 300 * fps;
const preview = path.resolve("tmp/STAR-5min.html");
const output = path.resolve("tmp/Copiloto-de-suporte-STAR-Full-HD.mp4");

async function draw(page, stream) {
  await page.goto(pathToFileURL(preview).href);
  await page.waitForFunction(() =>
    audio?.readyState >= 2 && Object.values(clips).every(v => v.readyState >= 2),
  );
  await page.evaluate(async fps => {
    if (audio.duration !== 300 || Object.keys(clips).length !== 6 || story.length !== 10)
      throw Error("Use a prévia completa com os dez capítulos e as seis gravações");
    for (const v of Object.values(clips)) v.onseeked = v.onloadeddata = null;
    const canvas = document.querySelector("canvas");
    if (canvas.width !== 1920 || canvas.height !== 1080) throw Error("Resolução inesperada");
    const config = {
      codec: "avc1.640028", width: 1920, height: 1080, framerate: fps,
      bitrate: 14000000, bitrateMode: "variable", latencyMode: "realtime",
      avc: {format: "annexb"},
    };
    const chunks = [];
    let count = 0, failed;
    const encoder = new VideoEncoder({
      output(chunk) {
        if (chunk.timestamp !== Math.round(count * 1000000 / fps))
          failed = Error("Sequência interrompida no quadro " + count);
        const bytes = new Uint8Array(chunk.byteLength);
        chunk.copyTo(bytes);
        chunks.push(bytes);
        count++;
      },
      error(e) { failed = e; },
    });
    if (!(await VideoEncoder.isConfigSupported(config)).supported)
      throw Error("Este Chrome não aceita a configuração H.264");
    encoder.configure(config);
    window.batch = async (from, to) => {
      for (let k = from; k < to; k++) {
        sec = k / fps;
        frame(sec);
        // Na transição do vídeo, esperar que o decodificador entregue o instante pedido.
        const pending = Object.values(clips).filter(v => v.seeking);
        if (pending.length) {
          await Promise.all(pending.map(v => new Promise((resolve,reject) => {
            const timer = setTimeout(() => reject(Error("Falha no quadro " + k)), 5000);
            v.addEventListener("seeked", () => {clearTimeout(timer); resolve();}, {once:true});
          })));
          frame(sec);
        }
        if (failed) throw failed;
        const sample = new VideoFrame(canvas, {timestamp:Math.round(k * 1000000 / fps)});
        encoder.encode(sample, {keyFrame:k % (2 * fps) === 0});
        sample.close();
        if (encoder.encodeQueueSize > 3) await encoder.flush();
      }
      await encoder.flush();
      if (failed) throw failed;
      if (count !== to) throw Error("Faltam quadros no lote " + to);
      if (to === fps * 300) encoder.close();
      const data = new Blob(chunks.splice(0));
      return new Promise((resolve,reject) => {
        const reader = new FileReader();
        reader.onload = () => resolve(reader.result.split(",")[1]);
        reader.onerror = reject;
        reader.readAsDataURL(data);
      });
    };
  },fps);
  for (let start = 0; start < frames; start += 150) {
    const end = Math.min(frames, start + 150);
    const encoded = await page.evaluate(([a,b]) => window.batch(a,b), [start,end]);
    fs.writeSync(stream, Buffer.from(encoded,"base64"));
    console.log(end + " / " + frames);
  }
}

async function main() {
  const dir = fs.mkdtempSync(path.resolve("tmp/star-render-"));
  const raw = path.join(dir,"quadros.h264");
  const narration = path.join(dir,"voz.mp3");
  const movie = path.join(dir,"montagem.mp4");
  const browser = await chromium.launch({channel:"chrome"});
  const stream = fs.openSync(raw,"wx");
  try {
    const page = await browser.newPage({offline:true});
    await draw(page,stream);
    const voice = await page.evaluate(() => source.split(",")[1]);
    fs.writeFileSync(narration, Buffer.from(voice, "base64"));
  } finally {
    fs.closeSync(stream);
    await browser.close();
  }
  execFileSync("ffmpeg",["-v","error","-r",String(fps),"-i",raw,"-i",narration,
    "-map","0:v:0","-map","1:a:0","-c:v","copy","-c:a","aac","-b:a","160k",
    "-movflags","+faststart","-metadata","title=Copiloto de suporte · Datathon",movie]);
  const {streams,format} = JSON.parse(execFileSync("ffprobe",["-v","error","-show_streams",
    "-show_format","-of","json",movie]));
  const [video, sound] = streams;
  assert.deepEqual([video.codec_name, video.width, video.height, Number(video.nb_frames),
    video.avg_frame_rate, sound.codec_name, Number(format.duration)],
    ["h264",1920,1080,frames,"30/1","aac",300]);
  assert(Math.abs(Number(sound.duration)-300) < 1/fps);
  fs.copyFileSync(movie,output);
  console.log(output);
}
main().catch(e=>{console.error(e.message);process.exitCode=1});
