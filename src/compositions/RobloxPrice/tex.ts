import * as THREE from "three";

/* ══ Canvas-текстуры (кэш по ключу: одна текстура на всю сессию рендера) ══ */
const CACHE = new Map<string, THREE.CanvasTexture>();
export const FONT = "Montserrat, 'Arial Black', sans-serif";

const make = (key: string, w: number, h: number, draw: (c: CanvasRenderingContext2D) => void, repeat?: [number, number]) => {
  const k = repeat ? `${key}|${repeat[0]}x${repeat[1]}` : key;
  const hit = CACHE.get(k);
  if (hit) return hit;
  const cv = document.createElement("canvas");
  cv.width = w;
  cv.height = h;
  draw(cv.getContext("2d")!);
  const t = new THREE.CanvasTexture(cv);
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 8;
  if (repeat) {
    t.wrapS = t.wrapT = THREE.RepeatWrapping;
    t.repeat.set(repeat[0], repeat[1]);
  }
  CACHE.set(k, t);
  return t;
};

const rr = (c: CanvasRenderingContext2D, x: number, y: number, w: number, h: number, r: number) => {
  c.beginPath();
  c.moveTo(x + r, y);
  c.arcTo(x + w, y, x + w, y + h, r);
  c.arcTo(x + w, y + h, x, y + h, r);
  c.arcTo(x, y + h, x, y, r);
  c.arcTo(x, y, x + w, y, r);
  c.closePath();
};

/* ── Лица (512×512, прозрачный фон, классический Roblox-декаль + белый пластырь у героя) ── */
export type Face = "tired" | "panic" | "scheming" | "smug" | "rich_eyes" | "shocked" | "npc" | "npc_mock" | "npc_sad" | "blink" | "angry" | "cry" | "laugh" | "surprised" | "happy";

export const faceTex = (f: Face, plaster: boolean) =>
  make(`face:${f}:${plaster}`, 512, 512, (c) => {
    const K = "#151515";
    c.lineCap = "round";
    c.lineJoin = "round";
    const eye = (x: number, y: number, rx: number, ry: number) => {
      c.fillStyle = K;
      c.beginPath();
      c.ellipse(x, y, rx, ry, 0, 0, Math.PI * 2);
      c.fill();
      if (ry > 8) {
        // два блика — «живые» мультяшные глаза, как в эталонах
        c.fillStyle = "#fff";
        c.beginPath();
        c.ellipse(x - rx * 0.28, y - ry * 0.38, rx * 0.36, ry * 0.26, 0, 0, Math.PI * 2);
        c.fill();
        c.beginPath();
        c.arc(x + rx * 0.3, y + ry * 0.35, Math.max(3, rx * 0.14), 0, Math.PI * 2);
        c.fill();
      }
    };
    const blush = () => {
      c.fillStyle = "rgba(255,120,130,.33)";
      [118, 394].forEach((x) => {
        c.beginPath();
        c.ellipse(x, 318, 42, 24, 0, 0, Math.PI * 2);
        c.fill();
      });
    };
    if (f !== "shocked" && f !== "panic" && f !== "angry") blush();
    const line = (pts: number[], w = 16, col = K) => {
      c.strokeStyle = col;
      c.lineWidth = w;
      c.beginPath();
      c.moveTo(pts[0], pts[1]);
      for (let i = 2; i < pts.length; i += 2) c.lineTo(pts[i], pts[i + 1]);
      c.stroke();
    };
    const L = 176, R = 336, Y = 236;
    if (f === "tired" || f === "blink") {
      eye(L, Y + 10, 30, f === "blink" ? 4 : 22);
      eye(R, Y + 10, 30, f === "blink" ? 4 : 22);
      if (f === "tired") {
        line([L - 40, Y - 6, L + 38, Y - 6], 14);
        line([R - 38, Y - 6, R + 40, Y - 6], 14);
        line([L - 26, Y + 46, L + 22, Y + 50], 6, "rgba(90,60,90,.55)");
        line([R - 22, Y + 50, R + 26, Y + 46], 6, "rgba(90,60,90,.55)");
      }
      line([206, 386, 300, 380], 14);
    } else if (f === "panic") {
      c.fillStyle = "#fff";
      [L, R].forEach((x) => {
        c.beginPath();
        c.ellipse(x, Y, 46, 54, 0, 0, Math.PI * 2);
        c.fill();
        c.lineWidth = 10;
        c.strokeStyle = K;
        c.stroke();
        c.fillStyle = K;
        c.beginPath();
        c.arc(x, Y + 6, 12, 0, Math.PI * 2);
        c.fill();
        c.fillStyle = "#fff";
      });
      line([L - 50, Y - 80, L + 30, Y - 64], 14);
      line([R - 30, Y - 64, R + 50, Y - 80], 14);
      c.fillStyle = K;
      c.beginPath();
      c.moveTo(200, 400);
      for (let i = 0; i <= 8; i++) c.lineTo(200 + i * 14, 386 + (i % 2 ? -12 : 10));
      c.lineTo(312, 430);
      c.quadraticCurveTo(256, 446, 200, 430);
      c.closePath();
      c.fill();
      // капля пота
      c.fillStyle = "#7fd3ff";
      c.beginPath();
      c.moveTo(430, 150);
      c.quadraticCurveTo(462, 206, 430, 222);
      c.quadraticCurveTo(398, 206, 430, 150);
      c.fill();
    } else if (f === "scheming" || f === "smug") {
      eye(L, Y + 12, 28, 14);
      eye(R, Y + 12, 28, 14);
      if (f === "scheming") {
        line([L - 40, Y - 34, L + 36, Y - 6], 15);
        line([R - 36, Y - 6, R + 40, Y - 34], 15);
      } else {
        line([L - 40, Y - 16, L + 36, Y - 14], 15);
        line([R - 36, Y - 40, R + 40, Y - 30], 15);
      }
      c.strokeStyle = K;
      c.lineWidth = 15;
      c.beginPath();
      c.moveTo(196, 372);
      c.quadraticCurveTo(268, 420, 330, 352);
      c.stroke();
    } else if (f === "rich_eyes") {
      c.font = `900 150px ${FONT}`;
      c.textAlign = "center";
      c.textBaseline = "middle";
      c.lineWidth = 12;
      c.strokeStyle = K;
      [L, R].forEach((x) => {
        c.strokeText("$", x, Y + 6);
        c.fillStyle = "#FFD23A";
        c.fillText("$", x, Y + 6);
      });
      c.fillStyle = K;
      c.beginPath();
      c.moveTo(176, 350);
      c.quadraticCurveTo(256, 470, 340, 350);
      c.closePath();
      c.fill();
      c.fillStyle = "#fff";
      c.fillRect(200, 352, 116, 20);
    } else if (f === "shocked") {
      c.fillStyle = "#fff";
      [L, R].forEach((x) => {
        c.beginPath();
        c.ellipse(x, Y, 50, 58, 0, 0, Math.PI * 2);
        c.fill();
        c.lineWidth = 12;
        c.strokeStyle = K;
        c.stroke();
      });
      line([L - 50, Y - 92, L + 34, Y - 78], 14);
      line([R - 34, Y - 78, R + 50, Y - 92], 14);
      c.fillStyle = K;
      c.beginPath();
      c.ellipse(256, 404, 38, 50, 0, 0, Math.PI * 2);
      c.fill();
    } else if (f === "angry") {
      eye(L, Y + 14, 28, 26);
      eye(R, Y + 14, 28, 26);
      line([L - 44, Y - 44, L + 34, Y - 14], 18);
      line([R - 34, Y - 14, R + 44, Y - 44], 18);
      c.strokeStyle = K;
      c.lineWidth = 15;
      c.beginPath();
      c.moveTo(200, 410);
      c.quadraticCurveTo(256, 370, 312, 410);
      c.stroke();
    } else if (f === "cry") {
      line([L - 30, Y + 4, L + 30, Y + 14], 14);
      line([R - 30, Y + 14, R + 30, Y + 4], 14);
      line([L - 36, Y - 40, L + 34, Y - 58], 13);
      line([R - 34, Y - 58, R + 36, Y - 40], 13);
      c.fillStyle = "#6fd0ff";
      [L, R].forEach((x) => {
        c.beginPath();
        c.moveTo(x - 14, Y + 20);
        c.lineTo(x + 14, Y + 20);
        c.lineTo(x + 18, 512);
        c.lineTo(x - 18, 512);
        c.fill();
      });
      c.fillStyle = K;
      c.beginPath();
      c.ellipse(256, 410, 46, 30, 0, Math.PI, 0);
      c.fill();
    } else if (f === "laugh" || f === "happy") {
      // глаза-дуги ^^ и широкий открытый рот
      line([L - 32, Y + 20, L, Y - 10, L + 32, Y + 20], 16);
      line([R - 32, Y + 20, R, Y - 10, R + 32, Y + 20], 16);
      c.fillStyle = K;
      c.beginPath();
      c.moveTo(180, 340);
      c.quadraticCurveTo(256, f === "laugh" ? 490 : 440, 332, 340);
      c.closePath();
      c.fill();
      c.fillStyle = "#e8657a";
      c.beginPath();
      c.ellipse(256, f === "laugh" ? 420 : 392, 40, 20, 0, 0, Math.PI * 2);
      c.fill();
    } else if (f === "surprised") {
      eye(L, Y, 30, 42);
      eye(R, Y, 30, 42);
      line([L - 40, Y - 84, L + 34, Y - 92], 13);
      line([R - 34, Y - 92, R + 40, Y - 84], 13);
      c.fillStyle = K;
      c.beginPath();
      c.ellipse(256, 410, 26, 34, 0, 0, Math.PI * 2);
      c.fill();
    } else {
      // NPC: классика Roblox
      eye(L + 10, Y + 8, 30, 40);
      eye(R - 10, Y + 8, 30, 40);
      c.strokeStyle = K;
      c.lineWidth = 14;
      c.beginPath();
      if (f === "npc_mock") {
        c.fillStyle = K;
        c.moveTo(186, 350);
        c.quadraticCurveTo(256, 470, 330, 350);
        c.closePath();
        c.fill();
        line([L - 30, Y - 50, L + 40, Y - 36], 14);
        line([R - 40, Y - 36, R + 30, Y - 50], 14);
      } else if (f === "npc_sad") {
        c.moveTo(200, 410);
        c.quadraticCurveTo(256, 360, 312, 410);
        c.stroke();
        line([L - 30, Y - 30, L + 36, Y - 50], 14);
        line([R - 36, Y - 50, R + 30, Y - 30], 14);
      } else {
        // открытая улыбка «D» с языком
        c.fillStyle = K;
        c.beginPath();
        c.moveTo(196, 356);
        c.quadraticCurveTo(256, 456, 316, 356);
        c.closePath();
        c.fill();
        c.fillStyle = "#e8657a";
        c.beginPath();
        c.ellipse(256, 398, 30, 16, 0, 0, Math.PI * 2);
        c.fill();
      }
    }
    if (plaster) {
      // белый пластырь на переносице
      c.save();
      c.translate(256, 300);
      c.rotate(-0.18);
      c.fillStyle = "#f7f7f2";
      rr(c, -62, -18, 124, 36, 12);
      c.fill();
      c.lineWidth = 4;
      c.strokeStyle = "#bdbdb2";
      c.stroke();
      c.fillStyle = "#d9d6c8";
      rr(c, -20, -14, 40, 28, 6);
      c.fill();
      c.fillStyle = "#b9b5a5";
      for (let i = 0; i < 3; i++) for (let j = 0; j < 2; j++) c.fillRect(-13 + i * 11, -7 + j * 10, 4, 4);
      c.restore();
    }
  });

/* ── Вязаная/тканевая фактура одежды (как у эталонов) ── */
export const knitTex = (base: string, rep: [number, number] = [1, 1], pattern: "knit" | "dots" | "stripes" = "knit") =>
  make(`knit:${base}:${pattern}`, 128, 128, (c) => {
    c.fillStyle = base;
    c.fillRect(0, 0, 128, 128);
    if (pattern === "dots") {
      c.fillStyle = "rgba(255,255,255,.55)";
      for (let y = 8; y < 128; y += 22) for (let x = (y / 22) % 2 ? 8 : 19; x < 128; x += 22) {
        c.beginPath();
        c.arc(x, y, 4, 0, Math.PI * 2);
        c.fill();
      }
    } else if (pattern === "stripes") {
      c.fillStyle = "rgba(255,255,255,.32)";
      for (let y = 0; y < 128; y += 32) c.fillRect(0, y, 128, 12);
    }
    // рубчик вязки
    for (let x = 0; x < 128; x += 8) {
      c.fillStyle = "rgba(0,0,0,.10)";
      c.fillRect(x, 0, 2, 128);
      c.fillStyle = "rgba(255,255,255,.07)";
      c.fillRect(x + 4, 0, 2, 128);
    }
    for (let i = 0; i < 260; i++) {
      c.fillStyle = `rgba(${i % 2 ? "255,255,255" : "0,0,0"},.06)`;
      c.fillRect((i * 37) % 128, (i * 61) % 128, 3, 2);
    }
  }, rep);

/* ── Ценник над головой: ширина по тексту ── */
export type TagStyle = "red" | "cyan" | "gold" | "grey" | "green";
const TAGC: Record<TagStyle, [string, string, string]> = {
  red: ["#2a0004", "#FF2B3A", "#FF4B55"],
  cyan: ["#00222a", "#00F0FF", "#7DF9FF"],
  gold: ["#2a1c00", "#FFC93C", "#FFE27A"],
  grey: ["#1d2126", "#9fb0bf", "#e8eef3"],
  green: ["#06240f", "#36E27A", "#B7FFCF"],
};
export const tagTex = (text: string, st: TagStyle) => {
  const meas = document.createElement("canvas").getContext("2d")!;
  meas.font = `900 120px ${FONT}`;
  const w = Math.ceil(meas.measureText(text).width + 140);
  const tex = make(`tag:${text}:${st}`, w, 220, (c) => {
    const [bg, rim, fg] = TAGC[st];
    rr(c, 10, 10, w - 20, 200, 44);
    c.fillStyle = bg;
    c.globalAlpha = 0.86;
    c.fill();
    c.globalAlpha = 1;
    c.lineWidth = 14;
    c.strokeStyle = rim;
    c.stroke();
    c.font = `900 120px ${FONT}`;
    c.textAlign = "center";
    c.textBaseline = "middle";
    c.shadowColor = rim;
    c.shadowBlur = 26;
    c.fillStyle = fg;
    c.fillText(text, w / 2, 116);
  });
  return { tex, aspect: w / 220 };
};

/* ── Стены с окнами ── */
export const wallTex = (base: string, win: string, rep: [number, number], frame = "#e9e2d0") =>
  make(`wall:${base}:${win}:${frame}`, 256, 256, (c) => {
    c.fillStyle = base;
    c.fillRect(0, 0, 256, 256);
    // кирпичная фактура
    c.globalAlpha = 0.12;
    c.fillStyle = "#000";
    for (let y = 0; y < 256; y += 16) for (let x = (y / 16) % 2 ? 0 : 16; x < 256; x += 32) c.fillRect(x, y, 2, 16);
    for (let y = 0; y < 256; y += 16) c.fillRect(0, y, 256, 2);
    c.globalAlpha = 1;
    c.fillStyle = frame;
    c.fillRect(56, 50, 144, 140);
    c.fillStyle = win;
    c.fillRect(66, 60, 124, 120);
    c.fillStyle = frame;
    c.fillRect(124, 60, 8, 120);
    c.fillStyle = "rgba(255,255,255,.28)";
    c.beginPath();
    c.moveTo(70, 176);
    c.lineTo(120, 64);
    c.lineTo(100, 64);
    c.lineTo(70, 130);
    c.fill();
  }, rep);

export const glassTex = (rep: [number, number], night = false) =>
  make(`glass:${night}`, 128, 128, (c) => {
    c.fillStyle = night ? "#0b1530" : "#5f8fc4";
    c.fillRect(0, 0, 128, 128);
    c.fillStyle = night ? "#ffd27a" : "#a9d2ff";
    c.fillRect(8, 8, 112, 54);
    c.fillStyle = night ? "#1a2a55" : "#8ab6ea";
    c.fillRect(8, 70, 112, 50);
    c.fillStyle = "#2d3e57";
    c.fillRect(0, 62, 128, 8);
  }, rep);

export const tileTex = (a: string, b: string, rep: [number, number], n = 2) =>
  make(`tile:${a}:${b}:${n}`, 256, 256, (c) => {
    const s = 256 / n;
    for (let i = 0; i < n; i++)
      for (let j = 0; j < n; j++) {
        c.fillStyle = (i + j) % 2 ? a : b;
        c.fillRect(i * s, j * s, s, s);
      }
    c.strokeStyle = "rgba(0,0,0,.15)";
    c.lineWidth = 3;
    for (let i = 0; i <= n; i++) {
      c.beginPath();
      c.moveTo(i * s, 0);
      c.lineTo(i * s, 256);
      c.moveTo(0, i * s);
      c.lineTo(256, i * s);
      c.stroke();
    }
  }, rep);

/* ── Банкнота $1 / пачка ── */
export const billTex = () =>
  make("bill", 512, 220, (c) => {
    c.fillStyle = "#cfe6bf";
    c.fillRect(0, 0, 512, 220);
    c.strokeStyle = "#3f7a3a";
    c.lineWidth = 12;
    c.strokeRect(12, 12, 488, 196);
    c.fillStyle = "#3f7a3a";
    c.beginPath();
    c.ellipse(256, 110, 62, 74, 0, 0, Math.PI * 2);
    c.fill();
    c.font = `900 96px ${FONT}`;
    c.textAlign = "center";
    c.textBaseline = "middle";
    c.fillStyle = "#cfe6bf";
    c.fillText("$", 256, 114);
    c.fillStyle = "#2c5e28";
    c.fillText("1", 70, 66);
    c.fillText("1", 442, 160);
  });

export const coinTex = () =>
  make("coin", 256, 256, (c) => {
    const g = c.createRadialGradient(110, 100, 10, 128, 128, 128);
    g.addColorStop(0, "#fff3b0");
    g.addColorStop(0.6, "#f2bf2b");
    g.addColorStop(1, "#a8740c");
    c.fillStyle = g;
    c.fillRect(0, 0, 256, 256);
    c.strokeStyle = "#8a5d05";
    c.lineWidth = 10;
    c.beginPath();
    c.arc(128, 128, 104, 0, Math.PI * 2);
    c.stroke();
    c.font = `900 110px ${FONT}`;
    c.textAlign = "center";
    c.textBaseline = "middle";
    c.fillStyle = "#8a5d05";
    c.fillText("$1", 128, 136);
  });

/* ── Экран треснувшего телефона ── */
export const phoneTex = (mode: "buy" | "market" | "dark" | "rules") =>
  make(`phone:${mode}`, 360, 720, (c) => {
    c.fillStyle = mode === "dark" ? "#06070c" : "#0d1424";
    c.fillRect(0, 0, 360, 720);
    c.textAlign = "center";
    c.textBaseline = "middle";
    if (mode === "buy") {
      c.fillStyle = "#7d8aa5";
      c.font = `700 30px ${FONT}`;
      c.fillText("ЦЕННИК · ЛОТ #000001", 180, 110);
      c.fillStyle = "#FF3B48";
      c.font = `900 96px ${FONT}`;
      c.fillText("$0.99", 180, 230);
      c.fillStyle = "#c9d3e6";
      c.font = `700 32px ${FONT}`;
      c.fillText("ВЛАДЕЛЕЦ: НЕТ", 180, 320);
      rr(c, 30, 430, 300, 130, 34);
      c.fillStyle = "#18d26e";
      c.fill();
      c.fillStyle = "#fff";
      c.font = `900 44px ${FONT}`;
      c.fillText("КУПИТЬ", 180, 475);
      c.fillText("СЕБЯ", 180, 522);
    } else if (mode === "rules") {
      c.fillStyle = "#ffd34f";
      c.font = `900 40px ${FONT}`;
      c.fillText("ПРАВИЛА", 180, 80);
      c.fillStyle = "#c9d3e6";
      c.font = `700 24px ${FONT}`;
      ["§1. Цена видна всем", "§2. Купить можно", "", "§3. Сдачи нет", "§4. Возврату не", "подлежит"].forEach((t, i) => c.fillText(t, 180, 160 + i * 52));
      c.fillStyle = "#ff3b48";
      c.font = `900 46px ${FONT}`;
      c.fillText("ЛЮБОГО", 180, 262);
      c.strokeStyle = "#ff3b48";
      c.lineWidth = 6;
      c.strokeRect(70, 232, 220, 60);
    } else if (mode === "market") {
      c.fillStyle = "#00F0FF";
      c.font = `900 44px ${FONT}`;
      c.fillText("РЫНОК", 180, 80);
      for (let i = 0; i < 7; i++) {
        c.fillStyle = i % 2 ? "#14203a" : "#101a30";
        c.fillRect(20, 130 + i * 78, 320, 70);
        c.fillStyle = "#c9d3e6";
        c.font = `700 26px ${FONT}`;
        c.textAlign = "left";
        c.fillText(`ДОЛГ #${(i * 37 + 113) % 900}`, 36, 165 + i * 78);
        c.textAlign = "right";
        c.fillStyle = "#36E27A";
        c.fillText(`+${(i * 13 + 7) % 90 + 10}%`, 324, 165 + i * 78);
        c.textAlign = "center";
      }
    }
    // трещины
    c.strokeStyle = "rgba(255,255,255,.75)";
    c.lineWidth = 3;
    const cr = [[250, 120, 210, 230, 260, 330, 230, 470], [210, 230, 120, 260, 40, 250], [260, 330, 340, 380], [230, 470, 150, 560, 170, 700], [210, 230, 300, 40]];
    cr.forEach((p) => {
      c.beginPath();
      c.moveTo(p[0], p[1]);
      for (let i = 2; i < p.length; i += 2) c.lineTo(p[i], p[i + 1]);
      c.stroke();
    });
  });

export const signTex = (text: string, fg: string, bg: string, w = 1024, h = 256, size = 150) =>
  make(`sign:${text}:${fg}:${bg}:${w}`, w, h, (c) => {
    c.fillStyle = bg;
    c.fillRect(0, 0, w, h);
    c.font = `900 ${size}px ${FONT}`;
    c.textAlign = "center";
    c.textBaseline = "middle";
    c.shadowColor = fg;
    c.shadowBlur = 20;
    c.fillStyle = fg;
    c.fillText(text, w / 2, h / 2 + 8);
  });
