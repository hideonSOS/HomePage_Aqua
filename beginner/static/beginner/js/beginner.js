document.addEventListener("DOMContentLoaded", () => {
  const items = document.querySelectorAll(".b-fade");
  if (!("IntersectionObserver" in window)) {
    items.forEach((el) => el.classList.add("b-visible"));
    return;
  }
  const io = new IntersectionObserver((entries) => {
    entries.forEach((entry) => {
      if (entry.isIntersecting) {
        entry.target.classList.add("b-visible");
        io.unobserve(entry.target);
      }
    });
  }, { threshold: 0.15 });
  items.forEach((el) => io.observe(el));
});

/* ===== 動画コーナー: YouTube IFrame API ===== */
(function () {
  const holder = document.getElementById("b-player");
  const cover = document.getElementById("b-player-cover");
  const wrap = document.getElementById("b-player-wrap");
  if (!holder || !cover) return;

  const videoId = holder.dataset.videoId;
  let player = null;
  let ready = false;
  let clickTimer = null;

  const tag = document.createElement("script");
  tag.src = "https://www.youtube.com/iframe_api";
  document.head.appendChild(tag);

  window.onYouTubeIframeAPIReady = function () {
    player = new YT.Player("b-player", {
      videoId: videoId,
      playerVars: {
        controls: 0,        // 操作バー非表示
        rel: 0,             // 関連動画を同じチャンネルに限定
        playsinline: 1,
        disablekb: 1,
        fs: 0,
        iv_load_policy: 3,  // アノテーション非表示
        loop: 1,
        playlist: videoId,  // loop=1 に必要
      },
      events: {
        onReady: function () { ready = true; },
        onStateChange: function (e) {
          if (e.data === YT.PlayerState.PLAYING) {
            cover.classList.remove("is-paused");
          } else if (e.data === YT.PlayerState.ENDED) {
            player.seekTo(0, true);   // 念のため自前でもループ
            player.playVideo();
          } else if (e.data === YT.PlayerState.PAUSED || e.data === YT.PlayerState.CUED) {
            cover.classList.add("is-paused");
          }
        },
      },
    });
  };

  function toggle() {
    if (!ready) return;
    if (player.getPlayerState() === YT.PlayerState.PLAYING) {
      player.pauseVideo();
    } else {
      player.playVideo();
    }
  }

  // シングルクリック=再生/停止、ダブルクリック=全画面（誤判定防止のため少し待つ）
  cover.addEventListener("click", function () {
    if (clickTimer) return;
    clickTimer = setTimeout(function () { clickTimer = null; toggle(); }, 250);
  });
  cover.addEventListener("dblclick", function () {
    clearTimeout(clickTimer);
    clickTimer = null;
    if (document.fullscreenElement) {
      document.exitFullscreen();
    } else if (wrap.requestFullscreen) {
      wrap.requestFullscreen();
    } else if (wrap.webkitRequestFullscreen) {
      wrap.webkitRequestFullscreen();
    }
  });
})();
