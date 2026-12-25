// Every baked file comes through here, so the loading bar can count the bytes as they arrive.
const TOTAL = 19.6e6;
export const load = { got: 0, get part() { return Math.min(1, this.got / TOTAL); } };

export async function grab(url) {
  const r = await fetch(url); if (!r.ok) throw new Error(`${url}: ${r.status}`);
  const count = new TransformStream({ transform(chunk, out) { load.got += chunk.byteLength; out.enqueue(chunk); } });
  return new Response(r.body.pipeThrough(count), { headers: { 'content-type': r.headers.get('content-type') || '' } });
}
