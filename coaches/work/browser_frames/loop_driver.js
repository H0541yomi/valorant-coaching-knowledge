/* Purpose: capture every job's frames in one YouTube tab without reloading, by navigating inside the page (YouTube's own SPA navigation) so this loop keeps running; reports progress to the local receiver. */
(() => {
  if (window.__frameLoopRunning) return 'already running';
  window.__frameLoopRunning = true;
  const receiver = 'http://127.0.0.1:8765';
  const sleep = (milliseconds) => new Promise((resolve) => setTimeout(resolve, milliseconds));
  const currentVideoId = () => new URL(location.href).searchParams.get('v');
  const navigateTo = (videoId) => document.querySelector('ytd-app').fire('yt-navigate', { endpoint: { commandMetadata: { webCommandMetadata: { url: '/watch?v=' + videoId, webPageType: 'WEB_PAGE_TYPE_WATCH', rootVe: 3832 } }, watchEndpoint: { videoId } } });
  const playerVideoId = () => { try { return document.querySelector('#movie_player').getVideoData().video_id; } catch (error) { return null; } };
  /** Capture all missing frames of the video currently loaded; returns a short status string. */
  async function captureCurrent(videoId) {
    const times = await (await fetch(receiver + '/times?id=' + videoId)).json();
    if (!times.length) return 'nothing missing';
    let video = null;
    for (let attempt = 0; attempt < 60 && !video; attempt++) {
      const candidate = document.querySelector('video');
      if (candidate && candidate.readyState >= 2 && playerVideoId() === videoId) video = candidate; else await sleep(250);
    }
    if (!video) return 'no video';
    for (let attempt = 0; attempt < 40; attempt++) {
      if (!document.querySelector('.html5-video-player.ad-showing')) break;
      document.querySelector('.ytp-skip-ad-button,.ytp-ad-skip-button-modern')?.click();
      await sleep(1000);
    }
    if (document.querySelector('.html5-video-player.ad-showing')) return 'ad';
    video.pause(); video.muted = true;
    let saved = 0;
    for (const time of times) {
      video.currentTime = time;
      await new Promise((resolve) => { video.addEventListener('seeked', resolve, { once: true }); setTimeout(resolve, 6000); });
      await sleep(350);
      const canvas = document.createElement('canvas'); canvas.width = 640; canvas.height = 360;
      canvas.getContext('2d').drawImage(video, 0, 0, 640, 360);
      const response = await fetch(receiver + '/' + videoId + '_' + time, { method: 'POST', body: canvas.toDataURL('image/jpeg', 0.8) });
      saved += response.ok;
    }
    return saved + '/' + times.length;
  }
  (async () => {
    let videoId = currentVideoId();
    while (videoId && videoId !== 'DONE') {
      let status;
      try { status = await captureCurrent(videoId); } catch (error) { status = 'error ' + error; }
      window.__frameLoopLast = videoId + ' ' + status;
      const next = await (await fetch(receiver + '/next?id=' + videoId)).text();
      if (next === 'DONE') { window.__frameLoopLast += ' ALLDONE'; break; }
      navigateTo(next);
      for (let attempt = 0; attempt < 40 && currentVideoId() !== next; attempt++) await sleep(250);
      videoId = next;
    }
    window.__frameLoopRunning = false;
  })();
  return 'started';
})()
