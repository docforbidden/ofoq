// تشخيص: هل innertube يعيد lengthSeconds من بيئة Node؟
const VID = process.argv[2] || "dQw4w9WgXcQ";

async function main() {
  const body = JSON.stringify({
    context: { client: { clientName: "MWEB", clientVersion: "2.20240101.00.00", hl: "ar", gl: "SA" } },
    videoId: VID,
    contentCheckOk: true,
    racyCheckOk: true,
  });
  try {
    const res = await fetch(
      "https://www.youtube.com/youtubei/v1/player?key=AIzaSyAO_FJ2SlqU8Q4STEHLGCilw_Y9_11qcW8",
      { method: "POST", headers: { "Content-Type": "application/json" }, body, signal: AbortSignal.timeout(12000) }
    );
    console.log("status:", res.status);
    const d = await res.json();
    console.log("playability:", d?.playabilityStatus?.status);
    console.log("videoDetails keys:", d?.videoDetails ? Object.keys(d.videoDetails).slice(0, 12).join(",") : "NONE");
    console.log("lengthSeconds:", d?.videoDetails?.lengthSeconds);
    console.log("title:", (d?.videoDetails?.title || "").slice(0, 50));
    console.log("descLen:", (d?.videoDetails?.shortDescription || "").length);
  } catch (e) {
    console.log("FAILED:", e?.name, e?.message?.slice(0, 120));
  }
}
main();
