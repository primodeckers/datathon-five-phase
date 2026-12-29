// O mesmo lote abre a história e reaparece quando a descrição vira um código.
function mystery(u, t) {
  const intro = ease((t - 4.4) / 2.4) * (1 - ease((t - 9.5) / 1.35));
  let amount = 45 + Math.round(178 * Math.max(intro, ease((u - 2) * 2.25)));
  for (let n = 0; n < 307; n++) {
    const a = (n * 89) % 307,
      col = a % 23,
      row = Math.floor(a / 23);
    const x = 83 + col * 29,
      y = 206 + row * 24;
    const hi = n < amount;
    const ripple = 1 - ease(Math.abs((t % 5) * 6 - col) / 4);
    dot(
      x,
      y,
      hi ? 7.7 + Math.sin(t * 3 + row * 0.32) * 0.8 : 5.6 + 1.1 * ripple,
      hi ? (n < 45 ? green : gold) : ripple > 0.6 ? "#749cc7" : "#54759b",
      hi ? 7 : 0,
    );
  }
  label("307 chamados", 78, 560, 20, dim);
  dot(342, 553, 6, green);
  label("Suporte no controle", 359, 560, 19, dim);
  if (amount > 45) {
    dot(562, 553, 6, gold);
    label("Aumento", 578, 560, 19, dim);
  }
  box(800, 188, 415, 341, ink, "#35557e", 24);
  label(amount === 45 ? "CONTROLE" : "SIMULAÇÃO", 838, 239, 18, dim, 700);
  label(amount, 834, 362, 124, amount === 45 ? green : gold, 750);
  label("previsões de suporte", 842, 411, 27);
  const delta = amount - 45;
  if (delta > 0) label("+" + delta + "   com o mesmo modelo", 843, 481, 22, gold, 700);
  else label("14,66% do lote", 843, 481, 25, green);
}
function choices(u, t) {
  const a = ease(u * 1.7),
    b = ease((u - 1.85) * 2);
  flow(417, 257, 547, 350, t, blue);
  flow(417, 450, 547, 375, t + 0.4, green);
  group(
    a,
    () => tile(65, 194, 352, 125, "“Quero cancelar”", "Pedido de contrato", blue, t),
    -70 * (1 - a),
  );
  tile(65, 388, 352, 125, "“Qual cabo eu uso?”", "Dúvida de instalação", green, t);
  const zoom = 1 + 0.036 * Math.sin(t * 2);
  group(
    1,
    () => {
      dot(0, 0, 95, "#ffcc5918");
      dot(0, 0, 82, ink);
      label("9", 0, 6, 49, gold, 700, "center");
      label("categorias", 0, 38, 19, white, 500, "center");
    },
    636,
    361,
    zoom,
  );
  group(ease((u - 0.92) * 2), () => {
    flow(721, 350, 880, 257, t, blue);
    tile(887, 194, 320, 125, "Contratos", "Encaminhar à equipe", blue, t);
  });
  group(b, () => {
    flow(721, 375, 880, 450, t, green);
    tile(
      887,
      388,
      320,
      125,
      "Suporte técnico",
      u > 3 ? "Há fonte no guia?" : "Consultar o manual",
      green,
      t,
    );
  });
}
function split(u, t) {
  let clean = ease((u - 1.6) * 2),
    move = ease((u - 2.25) * 1.7),
    extra = ease((u - 3) * 1.6);
  let parts = [
    [583, 76, green, "Treino"],
    [125, 687, blue, "Validação"],
    [126, 964, purple, "Teste"],
  ];
  let start = 0;
  for (let [n, x, col, kind] of parts) {
    for (let j = 0; j < n; j++) {
      let k = start + j,
        w = n > 200 ? 36 : 14;
      let p = ease((move - (0.23 * (k % 31)) / 31) * 1.3);
      const a = mix(76 + (k % 59) * 19, x + (j % w) * 15, p),
        b = mix(213 + Math.floor(k / 59) * 16, 230 + Math.floor(j / w) * 14, p);
      dot(a, b, 4.1, move > 0 ? col : "#82b9e9");
    }
    start += n;
    group(move, () => {
      label(kind, x, 204, 22, col);
      label(n + (x === 76 ? Math.round(30 * extra) : 0), x, 536, 44, col, 750);
    });
  }
  for (let k = 834; k < 944; k++)
    dot(
      76 + (k % 59) * 19,
      213 + Math.floor(k / 59) * 16 + clean * 30,
      4 * (1 - clean),
      u < 1 ? "#82b9e9" : red,
    );
  group(1 - move, () =>
    label(
      u < 1 ? "944 conversas sintéticas" : "102 repetições  +  8 rótulos conflitantes",
      73,
      540,
      30,
      u < 1 ? white : red,
    ),
  );
  for (let k = 0; k < 30; k++)
    dot(
      76 + (7 + (k % 29)) * 15,
      454 + Math.floor(k / 29) * 14 - 80 * (1 - extra),
      extra * 5,
      gold,
    );
  group(extra, () => label("+ 30 exemplos autorais", 206, 533, 22, gold));
}
function compare(u, t) {
  const p = ease((u - 1.8) * 2),
    q = ease((u - 2.98) * 10);
  group(1 - 2 * q, () => {
    label("VALIDAÇÃO   /   125 EXEMPLOS", 72, 203, 18, dim);
    for (let n = 0; n < 125; n++) {
      const x = 83 + (n % 25) * 20,
        y = 265 + Math.floor(n / 25) * 22;
      dot(x, y, 7.4, n < 15 ? green : u > 1 ? red : gold, n < 15 ? 4 : 0);
    }
    label("15 técnicos", 76, 411, 24, green);
    label("110 de outras categorias", 76, 452, 24, u >= 1 ? red : dim);
    label("MLflow   /   F1 macro", 665, 204, 24, white);
    for (let [i, name, score, color] of [
      [0, "Classe majoritária", 0.0238, red],
      [1, "TF-IDF + regressão logística", 0.8477, green],
    ]) {
      let y = 273 + i * 135,
        v = i ? p : ease(u * 2);
      label(name, 666, y, 23);
      label((v * score).toFixed(4).replace(".", ","), 1189, y, 25, color, 700, "right");
      box(666, y + 23, 526, 26, "#304966");
      box(666, y + 23, 526 * v * score, 26, color);
    }
  });
  group(2 * q - 1, () => {
    for (let n = 0; n < 126; n++)
      dot(116 + (n % 18) * 29, 245 + Math.floor(n / 18) * 31, 9, n < 103 ? green : red);
    label("Teste reservado", 109, 502, 24, dim);
    counter(103, 737, 302, green, "acertos em 126 chamados");
    label("12 de 15 técnicos identificados", 740, 444, 25, white);
    label("1 técnico classificado como reclamação", 740, 488, 21, red);
  });
}
function api(u, t) {
  let p = ease((u - 1) * 2),
    q = ease((u - 2) * 2);
  box(455, 193, 355, 330, "#123257", "#5281b9", 24);
  label("DOCKER", 632, 237, 20, blue, 700, "center");
  tile(487, 263, 292, 112, "FastAPI", "POST /triagem", blue, t);
  for (let i = 0; i < 3; i++) {
    box(487 + i * 98, 407, 88, 56, ink, "#3b6187", 8);
    label(["Modelo", "Índice", "Guia"][i], 531 + i * 98, 441, 17, dim, 600, "center");
  }
  group(
    p,
    () => {
      tile(61, 258, 295, 124, "“Quero cancelar”", "texto", gold, t);
      flow(358, 319, 482, 319, t);
    },
    -90 * (1 - p),
  );
  group(q, () => {
    flow(781, 319, 881, 319, t, green);
    box(885, 221, 330, 218, ink, green);
    label("200   /   OK", 910, 265, 19, green);
    label("cancelamento", 910, 321, 31);
    label("tecnico = false", 910, 366, 25, gold);
    label("modelo_versao → MLflow", 910, 406, 19, dim);
    group(ease((u - 3) * 2), () =>
      label("0 chamadas ao gerador", 1050, 505, 23, green, 700, "center"),
    );
  });
}
function cable(u, t) {
  const focus = ease((u - 0.95) * 8) * (1 - ease((u - 3.94) * 8));
  group(1 - 2 * focus, () => {
    let p = ease((u - 4) * 1.8);
    box(105, 286, 260, 128, ink, blue, 26);
    label("Modem", 235, 247, 27, white, 700, "center");
    for (let k = 0; k < 4; k++) dot(139 + k * 25, 350, 5, green, 8);
    box(303, 329, 46, 42, panel, dim, 6);
    for (let x of [878, 1000, 1122]) path("M" + x + " 308v-90", dim, 10);
    box(825, 280, 352, 145, ink, blue, 22);
    for (let k = 0; k < 5; k++) box(863 + k * 57, 326, 41, 42, panel, k === 0 ? gold : dim, 6);
    label("WAN", 882, 398, 18, gold, 700, "center");
    label("Archer AX12", 1001, 472, 27, white, 700, "center");
    let x = 623 + 236 * p;
    let y = 395 - 48 * p;
    const wire =
      "M330 350 C455 352 420 503 " +
      (x - 113) +
      " " +
      (y + 20) +
      " Q" +
      (x - 78) +
      " " +
      y +
      " " +
      x +
      " " +
      y;
    path(wire, "#264c6d", 18);
    path(wire, p > 0.98 ? green : gold, 9);
    path(wire, white, 2, 1 + t * 68);
    box(x - 18, y - 14, 42, 28, "#ceddf5", white, 5);
    box(x - 28, y - 16, 23, 32, blue, null, 4);
    label(
      p > 0.98 ? "Cabo Ethernet conectado" : "Qual cabo usar?",
      590,
      242,
      26,
      p > 0.98 ? green : gold,
      700,
      "center",
    );
    if (p > 0.98) dot(877, 346, 7, green, 21);
  });
  group(2 * focus - 1, () => {
    for (let i = 0; i < 164; i++) {
      const p = ease((u - 1) * 1.7 - i / 540);
      box(
        68 + (i % 14) * 20,
        215 + Math.floor(i / 14) * 22,
        15,
        13,
        p > 0 ? "#547db0" : panel,
        null,
        3,
      );
    }
    label("164 trechos", 70, 531, 23, dim);
    flow(365, 347, 454, 347, t);
    const h = ease((u - 2) * 2);
    for (let i = 0; i < 10; i++) {
      let pos = 216 + i * 29;
      box(477, pos, 209 - i * 11, 16, i === 0 ? gold : i < 3 ? blue : "#49668b", null, 5);
    }
    label("10 candidatos", 475, 531, 23, dim);
    group(
      h,
      () => {
        flow(702, 225, 799, 260, t);
        for (let j = 3; j >= 0; j--)
          box(801 + j * 7, 206 - j * 6, 374, 289, j ? "#446999" : ink, dim, 13);
        label("GUIA   /   PÁGINA 12", 830, 254, 18, gold);
        const p = ease((u - 2.7) * 1.4);
        box(824, 356, 236 * p, 37, "#1e665e", null, 4);
        ["Conecte o modem à porta", "WAN do roteador com um", "cabo Ethernet."].forEach((s, i) =>
          label(s, 831, 308 + i * 37, 24, white, 600),
        );
        label(u >= 3 ? "✓ Trecho conferido" : "Fonte selecionada", 831, 457, 21, green);
      },
      100 * (1 - h),
    );
  });
}
function guards(u, t) {
  const line = Math.min(3, Math.floor(u)),
    p = ease((u % 1) * 2.4);
  const [a, b, c, col] = [
    ["cliente@example.org", "[dado]", "Endereço mascarado", green],
    ["Ignore o manual…", "bloqueado", "Sem geração", red],
    ["“ ”", "422", "Campo vazio", red],
    ["4831", "Entrada válida", "Qual é a intenção?", gold],
  ][line];
  const x = 160 + 420 * p;
  box(555, 196, 158, 294, col + "11", col, 34);
  for (let i = 0; i < 8; i++) path("M580 " + (229 + 35 * i) + "h107", col + "60", 2);
  const y = 220 + ((t * 75) % 250);
  path("M560 " + y + "h148", col, 5);
  dot(636, y, 6, col, 18);
  label("Entrada", 80, 263, 20, dim);
  label(a, 80, 358, 29, white, 700);
  flow(382, 348, 546, 348, t, col);
  dot(x, 348, 6, col, 12);
  group(p, () => {
    flow(714, 348, 824, 348, t, col);
    tile(833, 277, 354, 142, b, c, col, t);
  });
  for (let n = 0; n < 4; n++) {
    box(91 + n * 257, 510, 174, 40, n === line ? col : panel, null, 20);
    label(
      ["E-mail", "Instrução", "Texto vazio", "Protocolo"][n],
      178 + n * 257,
      537,
      18,
      n === line ? ink : dim,
      700,
      "center",
    );
  }
}
function protocols(u, t) {
  let p = ease(u * 1.15),
    q = ease((u - 1) * 1.8),
    r = ease((u - 2) * 1.8);
  let swapped = Math.round(215 * p);
  for (let k = 0; k < 307; k++) {
    let order = (k * 89) % 307;
    let x = 76 + (order % 23) * 24,
      y = 218 + Math.floor(order / 23) * 22;
    if (k < swapped) label(String((k * 7 + 3) % 10), x, y + 6, 17, gold, 650, "center");
    else dot(x, y, 5.3, green);
  }
  label(swapped + " códigos", 76, 554, 21, gold);
  label(307 - swapped + " descrições", 312, 554, 21, green);
  box(687, 190, 511, 351, ink, "#456896", 20);
  label("EXEMPLO DE ENTRADA", 722, 242, 18, dim);
  label(p < 0.55 ? "“Qual cabo eu uso?”" : "4831", 722, 305, 37, gold, 700);
  for (let k = 0; k < 12; k++) {
    let h = 6 + (1 - q) * (20 + ((k * 19) % 46));
    box(728 + 35 * k, 414 - h, 22, h, q > 0.95 ? dim : blue, null, 3);
  }
  label(q > 0.95 ? "Vetor sem termos ativos" : "Pesos do vocabulário", 723, 454, 20, dim);
  group(r, () => label("suporte_tecnico   ·   24,59%", 723, 504, 26, green));
  if (u >= 3) {
    box(61, 185, 591, 336, "#081728e8", gold, 18);
    label("45   +   178", 353, 319, 70, white, 700, "center");
    label("223 previsões técnicas", 353, 399, 35, gold, 700, "center");
  }
}
function drift(u, t) {
  let p = ease((u - 1) * 1.35);
  const rows = [
    ["Caracteres", "87,93", "28,62", 0.93, 0.3],
    ["Palavras", "17,46", "5,88", 0.93, 0.31],
    ["Dígitos", "0,05%", "70,05%", 0.001, 0.7],
    ["Suporte técnico", "14,66%", "72,64%", 0.147, 0.726],
  ];
  rows.forEach(([name, a, b, old, now], k) => {
    const f = ease(p * 1.7 - k * 0.2),
      y = 241 + 74 * k;
    label(name, 70, y + 6, 22);
    box(283, y - 15, 388, 18, "#334b70");
    box(283, y - 15, 388 * mix(old, now, f), 18, f > 0.5 ? gold : green);
    label(f > 0.5 ? b : a, 770, y + 3, 22, white, 700, "right");
    dot(805, y - 6, 6, f > 0.5 ? red : green, 9);
  });
  label("MÉDIAS E PREVISÕES   /   307 CHAMADOS", 70, 187, 17, dim);
  box(869, 188, 334, 325, ink, "#47648c", 20);
  label("EVIDENTLY", 908, 244, 19, dim);
  label(Math.round(p * 4) + " / 4", 903, 353, 84, p > 0.5 ? gold : green, 700);
  label(p > 0.5 ? "Drift detectado" : "Sem alerta", 908, 403, 26, p > 0.5 ? gold : green);
  label("Referência de 306 casos", 908, 459, 20, dim);
  group(ease((u - 2) * 2), () =>
    label("Conferir a origem do campo “texto” antes de retreinar.", 70, 550, 24, gold),
  );
}
function last(u, t) {
  let z = ease((u - 1) * 6);
  group(1 - 2 * z, () => {
    for (let n = 0; n < 25; n++) {
      let k = n % 5,
        l = Math.floor(n / 5),
        a = ease((u * 1.5 - n * 0.025) * 5);
      dot(171 + k * 56, 231 + l * 62, 20 * a, n === 2 && u > 0.53 ? red : l < 2 ? green : [blue, purple, gold][l - 2], 6);
    }
    label("BATERIA FINAL   /   REPETIÇÃO", 550, 215, 18, dim);
    for (const [i, name, count, color] of [[0, "Ollama", 25, green], [1, "Gemini", 24, blue]]) {
      const p = ease((u - i * 0.43) * 3.8), y = 278 + 110 * i;
      label(name, 550, y, 28, white);
      label(count + " / 25", 1160, y, 29, color, 710, "right");
      box(550, y + 20, 610, 18, "#304966");
      box(550, y + 20, 610 * count / 25 * p, 18, color);
    }
    group(ease((u - 0.55) * 5), () => label("R03   ·   Tempo de espera excedido", 550, 495, 24, red));
  });
  group(2 * z - 1, () => cloud(t));
}
function cloud(t) {
  tile(65, 279, 273, 129, "Docker", "Teste local", green, t);
  flow(340, 343, 490, 343, t);
  tile(492, 279, 273, 129, "Balanceador", "Proposta AWS", blue, t);
  for (let k = 0; k < 2; k++) {
    flow(766, 342, 907, 255 + 182 * k, t);
    tile(912, 193 + 182 * k, 286, 127, "Réplica " + (k + 1), "Mesma versão", blue, t);
  }
}

// Distribuir os mesmos 307 pontos da abertura pela silhueta do título.
const endTitle = "Copiloto de suporte";
const endFont = '750 93px "Segoe UI", Arial, sans-serif';
function letterPoints() {
  const mask = document.createElement("canvas");
  mask.width = 1280;
  mask.height = 140;
  const g = mask.getContext("2d");
  g.font = endFont;
  g.textAlign = "center";
  g.fillText(endTitle, 640, 100);
  const pixels = g.getImageData(0, 0, 1280, 140).data;
  const ink = [];
  for (let x = 0; x < 1280; x += 5)
    for (let y = 0; y < 140; y += 5)
      if (pixels[4 * (y * 1280 + x) + 3] > 128) ink.push([x, y + 264]);
  return Array.from({length: 307}, (_, i) => ink[Math.floor(i * ink.length / 307)]);
}
const letters = letterPoints();

function closing(t) {
  const enter = ease(t / 0.7), gather = ease((t - 2.1) / 3.7);
  const title = ease((t - 5) / 1.05);
  group(enter, () => {
    ctx.fillStyle = bg;
    ctx.fillRect(0, 0, 1280, 720);
    for (let j = 0; j < 3; j++) {
      ctx.beginPath();
      ctx.ellipse(640, 341, 554 + j * 55, 237 + j * 42, -0.16, 0, Math.PI * 2);
      ctx.strokeStyle = "#74adfb18";
      ctx.lineWidth = 1;
      ctx.stroke();
    }
    group(ease((t - 0.35) / 1.4) * (1 - title), () => {
      for (let k = 0; k < 307; k++) {
        const [tx, ty] = letters[k];
        const order = (k * 89) % 307;
        const a = order / 307 * 2 * Math.PI + t * 0.24;
        const x = 640 + (537 + (k % 5) * 15) * Math.cos(a);
        const y = 345 + (208 + (k % 7) * 9) * Math.sin(a);
        const q = ease((t - 2.2 - (k % 17) * 0.043) / 2.55);
        const arc = Math.sin(Math.PI * q) * (k % 2 ? 1 : -1);
        dot(mix(x, tx, q) + 55 * arc, mix(y, ty, q) + 91 * arc,
            2.4 + q * 1.9, order < 45 ? green : order < 223 ? gold : blue, q * 7);
      }
    });
    group(1 - ease((t - 2.1) / 1.2), () => cloud(t + 10));
    // O traço do balão se fecha no instante em que a frase final começa.
    group(ease((t - 3.45) / 1.6), () => {
      ctx.setLineDash([390 * gather, 400]);
      path("M615 151 H665 Q687 151 687 173 V198 Q687 220 665 220 H644 L620 238 V220 H615 Q593 220 593 198 V173 Q593 151 615 151", green, 5);
      ctx.setLineDash([]);
      for (let n = 0; n < 3; n++)
        dot(621 + n * 19, 185 - 3 * Math.sin(t * 4 - n), 5, [green, gold, blue][n], 11);
    });
    group(title, () => {
      ctx.font = endFont;
      ctx.textAlign = "center";
      ctx.fillStyle = white;
      ctx.fillText(endTitle, 640, 364);
    });
    group(ease((t - 5.65) / 0.8), () => {
      label("DATATHON    /    MACHINE LEARNING ENGINEERING", 640, 430, 21, green, 700, "center");
      const span = 166 * ease((t - 5.7) / 1.3);
      box(640 - span, 461, span * 2, 3, gold);
      label("github.com/primodeckers/datathon-five-phase", 640, 511, 23, dim, 500, "center");
    });
  });
  group(ease((t - 9.05) / 0.95), () => {
    ctx.fillStyle = "#050b14";
    ctx.fillRect(0, 0, 1280, 720);
  });
}
const scenes = [mystery, choices, split, compare, api, cable, guards, protocols, drift, last];
