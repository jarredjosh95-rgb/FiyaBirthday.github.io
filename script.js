(function () {
  const prefersReducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const canvas = document.getElementById("confetti");
  const context = canvas.getContext("2d");
  const openLetter = document.getElementById("open-letter");
  const celebrate = document.getElementById("start-celebration");
  const makeWish = document.getElementById("make-wish");
  const wishStage = document.querySelector(".wish-stage");
  const wishMessage = document.getElementById("wish-message");
  const floatLayer = document.querySelector(".float-layer");
  const colors = ["#f6c85f", "#ef7aa8", "#74d7cb", "#b78cff", "#f1796c", "#fff8ef"];
  let particles = [];
  let animationFrame = 0;

  function resizeCanvas() {
    const scale = window.devicePixelRatio || 1;
    canvas.width = Math.floor(window.innerWidth * scale);
    canvas.height = Math.floor(window.innerHeight * scale);
    context.setTransform(scale, 0, 0, scale, 0, 0);
  }

  function randomBetween(min, max) {
    return Math.random() * (max - min) + min;
  }

  function createFloaters() {
    if (prefersReducedMotion || !floatLayer) {
      return;
    }

    const heartColors = ["#ef7aa8", "#f6c85f", "#74d7cb", "#b78cff"];
    for (let index = 0; index < 18; index += 1) {
      const heart = document.createElement("span");
      heart.className = "floating-heart";
      heart.style.left = `${randomBetween(3, 96)}%`;
      heart.style.bottom = `${randomBetween(-20, 18)}%`;
      heart.style.setProperty("--duration", `${randomBetween(11, 20)}s`);
      heart.style.setProperty("--drift-x", `${randomBetween(-90, 120)}px`);
      heart.style.setProperty("--heart-color", heartColors[index % heartColors.length]);
      heart.style.animationDelay = `${randomBetween(-20, 0)}s`;
      floatLayer.appendChild(heart);
    }
  }

  function burst(amount) {
    if (prefersReducedMotion) {
      return;
    }

    const originX = window.innerWidth * randomBetween(0.24, 0.76);
    const originY = window.innerHeight * randomBetween(0.18, 0.35);

    for (let index = 0; index < amount; index += 1) {
      particles.push({
        x: originX,
        y: originY,
        vx: randomBetween(-6.4, 6.4),
        vy: randomBetween(-8.2, -2.2),
        gravity: randomBetween(0.12, 0.22),
        size: randomBetween(6, 13),
        rotation: randomBetween(0, Math.PI * 2),
        spin: randomBetween(-0.22, 0.22),
        color: colors[Math.floor(Math.random() * colors.length)],
        life: randomBetween(74, 118),
        maxLife: 118,
      });
    }

    if (!animationFrame) {
      animationFrame = requestAnimationFrame(updateParticles);
    }
  }

  function updateParticles() {
    context.clearRect(0, 0, window.innerWidth, window.innerHeight);

    particles = particles.filter((particle) => {
      particle.x += particle.vx;
      particle.y += particle.vy;
      particle.vy += particle.gravity;
      particle.rotation += particle.spin;
      particle.life -= 1;

      const alpha = Math.max(particle.life / particle.maxLife, 0);
      context.save();
      context.globalAlpha = alpha;
      context.translate(particle.x, particle.y);
      context.rotate(particle.rotation);
      context.fillStyle = particle.color;
      context.fillRect(-particle.size / 2, -particle.size / 2, particle.size, particle.size * 0.64);
      context.restore();

      return particle.life > 0 && particle.y < window.innerHeight + 40;
    });

    if (particles.length) {
      animationFrame = requestAnimationFrame(updateParticles);
    } else {
      animationFrame = 0;
      context.clearRect(0, 0, window.innerWidth, window.innerHeight);
    }
  }

  function playChime() {
    if (prefersReducedMotion) {
      return;
    }

    const AudioContext = window.AudioContext || window.webkitAudioContext;
    if (!AudioContext) {
      return;
    }

    const audio = new AudioContext();
    const notes = [523.25, 659.25, 783.99, 1046.5];

    notes.forEach((frequency, index) => {
      const oscillator = audio.createOscillator();
      const gain = audio.createGain();
      oscillator.type = "sine";
      oscillator.frequency.value = frequency;
      gain.gain.setValueAtTime(0, audio.currentTime + index * 0.08);
      gain.gain.linearRampToValueAtTime(0.12, audio.currentTime + index * 0.08 + 0.02);
      gain.gain.exponentialRampToValueAtTime(0.001, audio.currentTime + index * 0.08 + 0.34);
      oscillator.connect(gain);
      gain.connect(audio.destination);
      oscillator.start(audio.currentTime + index * 0.08);
      oscillator.stop(audio.currentTime + index * 0.08 + 0.36);
    });
  }

  openLetter.addEventListener("click", () => {
    document.getElementById("letter").scrollIntoView({ behavior: prefersReducedMotion ? "auto" : "smooth" });
    burst(90);
  });

  celebrate.addEventListener("click", () => {
    burst(150);
    playChime();
  });

  makeWish.addEventListener("click", () => {
    wishStage.classList.add("wished");
    wishMessage.textContent = "Wish made. May it find you in the sweetest way.";
    burst(180);
    playChime();

    window.setTimeout(() => {
      wishStage.classList.remove("wished");
    }, 2400);
  });

  window.addEventListener("resize", resizeCanvas);
  resizeCanvas();
  createFloaters();
})();
