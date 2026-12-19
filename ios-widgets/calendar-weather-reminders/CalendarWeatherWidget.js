// Variables used by Scriptable.
// These must be at the very top of the file. Do not edit.
// icon-color: coral; icon-glyph: calendar-alt;

/**
 * 日历 + 日程 + 天气 中号小组件 (Medium Widget · 最佳实践版)
 *
 * 亮点特性：
 * - 自动适配 iOS 浅色 / 深色模式（浅色 1:1 保留原图纯净白底与配色）
 * - 分区独立点击：点天气开「天气」、点日程跳该日程当天、点底部周历跳对应日期
 * - 智能日程时间：自动识别「进行中 / 今天 / 明天 / 全天」，无第 2 条日程时自动留白不显示多余 "-"
 * - 天气语义图标配色 + 免费免 Key Open-Meteo 实时天气 + 本地容错缓存
 * - 支持在桌面小组件「Parameter」参数栏直接填 "纬度,经度" 固定城市（留空则自动定位）
 */

// ==================== 用户可自定义配置 ====================
const CONFIG = {
  // 外观与主题
  autoDarkMode: true,             // true = 随系统自动切换深浅模式；false = 始终纯白浅色
  glassStyle: "subtle",           // iOS 26/27 液态玻璃边缘效果："subtle"（精致微光，推荐）/ "vivid"（通透高光）/ "off"（关闭，纯色哑光）

  // 日程 & 提醒事项设置（方式 1：混排按时间先后展示）
  eventsTitle: "Events",
  lookAheadDays: 60,              // 读取未来多少天内的日程与提醒
  calendarNames: [],              // 留空 [] 读取所有日历；如需限定可填如 ["工作", "个人", "生日"]
  showReminders: true,            // true = 混排显示系统「提醒事项」（Reminders）
  reminderListNames: [],          // 留空 [] 读取所有提醒列表；如需限定可填如 ["提醒事项", "工作"]
  includeUndatedReminders: false, // false = 仅显示设了截止日期的提醒；true = 也包含无日期的待办
  useCalendarColor: false,        // false = 原版珊瑚红+暖黄撞色（更有层次）；true = 跟随系统日历/提醒列表本色
  smartTimeFormat: true,          // true = 显示 "今天 14:00-15:00 / 01/02 全天"；false = 统一 "MM/dd HH:mm-HH:mm"

  // 天气设置（免费免 Key 的 Open-Meteo 接口）
  fixedLocation: null,            // 可选固定坐标，如 { lat: 31.2304, lon: 121.4737 }；留空自动定位
  semanticWeatherColor: true,     // true = 晴黄/雨蓝/阴灰语义配色；false = 统一黄色 (#FED120)
  tempUnit: "celsius",            // "celsius" (°C) 或 "fahrenheit" (°F)
  weatherCacheMinutes: 20,        // 天气缓存分钟数（省电且避免刷新闪烁）

  // 周历设置
  dimWeekend: true,               // 周六/周日文字略微弱化，工作日与周末一目了然
  showWeekTray: true,             // 底部极淡圆角托底（方案 A）
  showWeekEventDots: true,        // 本周有日程的日期在「周x」右上角显示提示圆点（方案 A2）

  // 分区点击动作（可改为任意 iOS URL Scheme 或 shortcuts://run-shortcut?name=...）
  tapUrls: {
    background: "calshow://",     // 空白处：打开日历今天
    dateHeader: "calshow://",     // 左上「12月 2026」：打开日历今天
    weather: "weather://",        // 顶部天气图标 + 温度：打开系统天气
    eventsHeader: "calshow://",   // 「Events」标题：打开日历今天（也可改为提醒事项 "x-apple-reminderkit://"）
    bigDay: "calshow://",         // 右侧大号日期（如 18）：打开日历今天
    eventJumpToDate: true,        // 点某条日程：直接跳到日历中该日程当天
    eventFallback: "calshow://",  // 无日程时点击日程区：打开日历今天
    reminder: "x-apple-reminderkit://", // 点提醒事项条目：直接打开系统「提醒事项」App
    weekDayJumpToDate: true,      // 点底部「周一~周日」任意一天：直接跳到日历中那一天
  },
};

// ==================== 动态配色（浅色 / 深色） ====================
function dynColor(lightHex, darkHex) {
  return CONFIG.autoDarkMode
    ? Color.dynamic(new Color(lightHex), new Color(darkHex))
    : new Color(lightHex);
}

function dynColorAlpha(lightHex, lightAlpha, darkHex, darkAlpha) {
  return CONFIG.autoDarkMode
    ? Color.dynamic(new Color(lightHex, lightAlpha), new Color(darkHex, darkAlpha))
    : new Color(lightHex, lightAlpha);
}

function isDarkModeActive() {
  if (!CONFIG.autoDarkMode) return false;
  try {
    return !(Color.dynamic(Color.white(), Color.black()).red);
  } catch (_) {
    return Device.isUsingDarkAppearance();
  }
}

const THEME = {
  bg: dynColor("#FFFFFF", "#1C1C1E"),
  month: dynColor("#010101", "#F2F2F7"),
  year: dynColor("#4A4A4A", "#AEAEB2"),
  divider: dynColor("#C7C7CC", "#48484A"),
  temp: dynColor("#030303", "#F2F2F7"),
  bigDay: dynColor("#4C4C4C", "#E5E5EA"),
  eventsHeader: dynColor("#1F7AE2", "#4DA3FF"),
  event1FallbackBar: dynColor("#FE635E", "#FF6961"),
  event2FallbackBar: dynColor("#F9CC0A", "#FFD60A"),
  emptyBar: dynColor("#D1D1D6", "#48484A"),
  eventTitle: dynColor("#1A1A1A", "#F2F2F7"),
  eventTime: dynColor("#636366", "#98989D"),
  liveBadge: dynColor("#FE635E", "#FF6961"),
  reminderAccent: dynColor("#F59E0B", "#FF9F0A"),
  weekTrayBg: dynColor("#F2F2F7", "#2C2C2E"),
  weekTrayGlassBorder: dynColorAlpha("#000000", 0.06, "#FFFFFF", 0.14),
  eventDot: dynColor("#1F7AE2", "#4DA3FF"),
  reminderDot: dynColor("#F59E0B", "#FF9F0A"),
  weekday: dynColor("#555558", "#C7C7CC"),
  weekdayToday: dynColor("#1A1A1A", "#FFFFFF"),
  weekend: dynColor("#9E9EA4", "#6E6E73"),
  date: dynColor("#1A1A1A", "#F2F2F7"),
  dateWeekend: dynColor("#7A7A80", "#8E8E93"),
  todayBg: dynColor("#FD736B", "#FF6961"),
  todayText: dynColor("#1A1A1A", "#FFFFFF"),
};

// ==================== 主入口 ====================
const widget = await createWidget();

if (config.runsInWidget) {
  Script.setWidget(widget);
} else {
  await widget.presentMedium();
}
Script.complete();

// ==================== 根据机型计算中号小组件精确尺寸 ====================
function getMediumWidgetMetrics() {
  const sz = Device.screenSize();
  const sw = Math.min(sz.width, sz.height);
  if (sw >= 428) {
    // Pro Max / Plus (364 × 170 pt) — 方案 A2（同心圆角托底 + 星期右上角圆点 + 液态玻璃边缘）
    return {
      widgetW: 364, widgetH: 170, outerRadius: 25,
      padTop: 10, padLeft: 15, padBottom: 9.5, padRight: 15,
      monthSize: 21, yearSize: 18, sepSize: 16, iconSize: 21, tempSize: 19,
      topGap1: 6, topGap2: 7, topGapIcon: 5,
      gapTopToEvents: 8.5, gapHeaderToEvent: 4.5, gapBetweenEvents: 5.5,
      dayFontSize: 118, dayTopOffset: 5,
      eventsHeaderSize: 10.5, eventTitleSize: 10.5, eventTimeSize: 9.5, eventBarH: 21,
      weekTrayPadTop: 6, weekTrayPadBottom: 4.5, weekTrayPadH: 12, weekTrayRadius: 16,
      weekColW: 30, weekLabelSize: 10.5, weekNumSize: 13.5, weekInnerGap: 3.5,
    };
  }
  if (sw >= 390) {
    // 标准版 / Pro (338 × 158 pt)
    return {
      widgetW: 338, widgetH: 158, outerRadius: 23.5,
      padTop: 9, padLeft: 14, padBottom: 8.5, padRight: 14,
      monthSize: 19.5, yearSize: 17, sepSize: 15, iconSize: 19, tempSize: 18,
      topGap1: 5, topGap2: 6, topGapIcon: 4,
      gapTopToEvents: 7, gapHeaderToEvent: 4, gapBetweenEvents: 4.5,
      dayFontSize: 109, dayTopOffset: 4,
      eventsHeaderSize: 10, eventTitleSize: 10, eventTimeSize: 9, eventBarH: 20,
      weekTrayPadTop: 5.5, weekTrayPadBottom: 4, weekTrayPadH: 11, weekTrayRadius: 15,
      weekColW: 29, weekLabelSize: 10, weekNumSize: 13, weekInnerGap: 3,
    };
  }
  // Mini / SE (292 × 141 pt)
  return {
    widgetW: 292, widgetH: 141, outerRadius: 21.5,
    padTop: 7, padLeft: 11, padBottom: 7, padRight: 11,
    monthSize: 17.5, yearSize: 15, sepSize: 13.5, iconSize: 17, tempSize: 16,
    topGap1: 4, topGap2: 5, topGapIcon: 4,
    gapTopToEvents: 5, gapHeaderToEvent: 3, gapBetweenEvents: 4,
    dayFontSize: 94, dayTopOffset: 3,
    eventsHeaderSize: 9.5, eventTitleSize: 9.5, eventTimeSize: 8.5, eventBarH: 18,
    weekTrayPadTop: 5, weekTrayPadBottom: 3.5, weekTrayPadH: 9, weekTrayRadius: 14,
    weekColW: 27, weekLabelSize: 9.5, weekNumSize: 12, weekInnerGap: 2.5,
  };
}

// 用 DrawContext 精准裁去上下空白 + 逐字光学字距（Optical Kerning）
// 解决 HelveticaNeue-Light 等宽排布下 "1" 右侧留白过大（21.1%）、导致 "18" 间距过宽的问题
function renderBigDayImage(dayStr, fontSize) {
  const digitMetrics = {
    "0": { inkX: 0.034, inkW: 0.488 },
    "1": { inkX: 0.097, inkW: 0.248 },
    "2": { inkX: 0.036, inkW: 0.461 },
    "3": { inkX: 0.029, inkW: 0.484 },
    "4": { inkX: 0.030, inkW: 0.486 },
    "5": { inkX: 0.036, inkW: 0.473 },
    "6": { inkX: 0.040, inkW: 0.482 },
    "7": { inkX: 0.051, inkW: 0.450 },
    "8": { inkX: 0.037, inkW: 0.482 },
    "9": { inkX: 0.034, inkW: 0.482 },
  };
  const imgW = Math.ceil(fontSize * 1.06);
  const imgH = Math.ceil(fontSize * 0.77);
  const drawY = -Math.round(fontSize * 0.226);
  const rightPad = fontSize * 0.02;
  const charBoxW = Math.ceil(fontSize * 0.7);
  const charBoxH = Math.ceil(fontSize * 1.25);

  const ctx = new DrawContext();
  ctx.size = new Size(imgW, imgH);
  ctx.opaque = false;
  ctx.respectScreenScale = true;
  ctx.setFont(new Font("HelveticaNeue-Light", fontSize));
  ctx.setTextColor(Color.white());
  ctx.setTextAlignedLeft();

  const chars = String(dayStr).split("");
  if (chars.length === 2) {
    const m0 = digitMetrics[chars[0]] || digitMetrics["8"];
    const m1 = digitMetrics[chars[1]] || digitMetrics["8"];
    // 光学字距：首字为 "1" 时保持 10.5% 优雅呼吸感（原默认等宽高达 24.8%），其余数字 8.2%
    const gap = (chars[0] === "1" ? 0.105 : 0.082) * fontSize;

    const d1InkRight = imgW - rightPad;
    const d1InkLeft = d1InkRight - m1.inkW * fontSize;
    const d1DrawX = d1InkLeft - m1.inkX * fontSize;

    const d0InkRight = d1InkLeft - gap;
    const d0InkLeft = d0InkRight - m0.inkW * fontSize;
    const d0DrawX = d0InkLeft - m0.inkX * fontSize;

    ctx.drawTextInRect(chars[0], new Rect(d0DrawX, drawY, charBoxW, charBoxH));
    ctx.drawTextInRect(chars[1], new Rect(d1DrawX, drawY, charBoxW, charBoxH));
  } else {
    const m0 = digitMetrics[chars[0]] || digitMetrics["8"];
    const d0InkRight = imgW - rightPad;
    const d0DrawX = d0InkRight - (m0.inkX + m0.inkW) * fontSize;
    ctx.drawTextInRect(chars[0], new Rect(d0DrawX, drawY, charBoxW, charBoxH));
  }

  return { image: ctx.getImage(), width: imgW, height: imgH };
}

// ==================== 渲染 iOS 26/27 风格液态玻璃边缘背景 ====================
// 沿着圆角外框逐段绘制方向性镜面高光（左上主高光 + 右下反射光 + 内侧柔光折射）
function buildRoundedRectPoints(w, h, r, inset) {
  const x0 = inset;
  const y0 = inset;
  const x1 = w - inset;
  const y1 = h - inset;
  const cr = Math.max(4, r - inset);
  const pts = [];
  const arcSteps = 18;
  const edgeStepsH = 28;
  const edgeStepsV = 12;

  const pushArc = (cx, cy, a0, a1) => {
    for (let i = 0; i < arcSteps; i++) {
      const a = a0 + ((a1 - a0) * i) / arcSteps;
      pts.push({ x: cx + Math.cos(a) * cr, y: cy + Math.sin(a) * cr });
    }
  };
  const pushLine = (ax, ay, bx, by, steps) => {
    for (let i = 0; i < steps; i++) {
      const t = i / steps;
      pts.push({ x: ax + (bx - ax) * t, y: ay + (by - ay) * t });
    }
  };

  // 顺时针绕外框一圈：上边 -> 右上角 -> 右边 -> 右下角 -> 下边 -> 左下角 -> 左边 -> 左上角
  pushLine(x0 + cr, y0, x1 - cr, y0, edgeStepsH);
  pushArc(x1 - cr, y0 + cr, -Math.PI / 2, 0);
  pushLine(x1, y0 + cr, x1, y1 - cr, edgeStepsV);
  pushArc(x1 - cr, y1 - cr, 0, Math.PI / 2);
  pushLine(x1 - cr, y1, x0 + cr, y1, edgeStepsH);
  pushArc(x0 + cr, y1 - cr, Math.PI / 2, Math.PI);
  pushLine(x0, y1 - cr, x0, y0 + cr, edgeStepsV);
  pushArc(x0 + cr, y0 + cr, Math.PI, Math.PI * 1.5);

  return pts;
}

function renderLiquidGlassBackground(w, h, outerRadius, isDark, style) {
  const vivid = style === "vivid";
  const ctx = new DrawContext();
  ctx.size = new Size(w, h);
  ctx.opaque = true;
  ctx.respectScreenScale = true;

  // 1. 严格保留原本的卡片底色（深色 #1C1C1E / 浅色纯白 #FFFFFF），不加任何偏色
  ctx.setFillColor(new Color(isDark ? "#1C1C1E" : "#FFFFFF"));
  ctx.fillRect(new Rect(0, 0, w, h));

  // 2. 仅在边缘叠加中性无偏色的液态玻璃方向性高光（左上主高光 + 右下反射光 + 极轻内侧折射晕）
  const cx = w / 2;
  const cy = h / 2;
  const rimConfigs = isDark
    ? [
        {
          inset: 1.8,
          lineW: 2.6,
          color: "#FFFFFF",
          base: vivid ? 0.025 : 0.015,
          peakTL: vivid ? 0.14 : 0.085,
          peakBR: vivid ? 0.085 : 0.05,
        },
        {
          inset: 0.7,
          lineW: 1.1,
          color: "#FFFFFF",
          base: vivid ? 0.085 : 0.055,
          peakTL: vivid ? 0.50 : 0.34,
          peakBR: vivid ? 0.30 : 0.19,
        },
      ]
    : [
        // 浅色纯白卡片：极细中性灰折射内边 + 左上/右下微弱镜面反光，不改变纯白底色
        {
          inset: 1.6,
          lineW: 2.2,
          color: "#000000",
          base: vivid ? 0.022 : 0.012,
          peakTL: vivid ? 0.035 : 0.02,
          peakBR: vivid ? 0.055 : 0.035,
        },
        {
          inset: 0.65,
          lineW: 1.0,
          color: "#000000",
          base: vivid ? 0.07 : 0.045,
          peakTL: vivid ? 0.04 : 0.025,
          peakBR: vivid ? 0.12 : 0.08,
        },
      ];

  for (const cfg of rimConfigs) {
    const pts = buildRoundedRectPoints(w, h, outerRadius, cfg.inset);
    const n = pts.length;
    ctx.setLineWidth(cfg.lineW);
    for (let i = 0; i < n; i++) {
      const p1 = pts[i];
      const p2 = pts[(i + 1) % n];
      const mx = (p1.x + p2.x) * 0.5;
      const my = (p1.y + p2.y) * 0.5;
      const dx = (mx - cx) / (w * 0.5);
      const dy = (my - cy) / (h * 0.5);
      const len = Math.hypot(dx, dy) || 1;
      const vx = dx / len;
      const vy = dy / len;

      const dTL = Math.max(0, vx * -0.74 + vy * -0.67);
      const dBR = Math.max(0, vx * 0.74 + vy * 0.67);
      const alpha = Math.min(
        1,
        cfg.base + Math.pow(dTL, 2.0) * cfg.peakTL + Math.pow(dBR, 2.4) * cfg.peakBR
      );

      const seg = new Path();
      seg.move(new Point(p1.x, p1.y));
      seg.addLine(new Point(p2.x, p2.y));
      ctx.addPath(seg);
      ctx.setStrokeColor(new Color(cfg.color, alpha));
      ctx.strokePath();
    }
  }

  return ctx.getImage();
}

// ==================== 构建小组件 ====================
async function createWidget() {
  const now = new Date();
  const M = getMediumWidgetMetrics();
  const [weather, agendaData] = await Promise.all([
    fetchWeather(),
    fetchAgendaData(now, 2),
  ]);
  const { items, weekEventDays, weekReminderDays } = agendaData;

  const w = new ListWidget();
  if (CONFIG.glassStyle && CONFIG.glassStyle !== "off") {
    const isDark = isDarkModeActive();
    w.backgroundImage = renderLiquidGlassBackground(
      M.widgetW,
      M.widgetH,
      M.outerRadius,
      isDark,
      CONFIG.glassStyle
    );
  } else {
    w.backgroundColor = THEME.bg;
  }
  w.setPadding(M.padTop, M.padLeft, M.padBottom, M.padRight);
  w.refreshAfterDate = new Date(Date.now() + 15 * 60 * 1000);
  if (CONFIG.tapUrls.background) {
    w.url = CONFIG.tapUrls.background;
  }

  // ---------- 上半区：左侧(顶栏 + 日程) + 右侧(超大日期) ----------
  const upperRow = w.addStack();
  upperRow.layoutHorizontally();
  upperRow.topAlignContent();

  // 左侧列（撑满右侧大号日期之外的所有宽度，避免顶部 "12月" 被挤压成 "..."）
  const leftCol = upperRow.addStack();
  leftCol.layoutVertically();
  leftCol.topAlignContent();

  // 1. 顶部栏：12月 2026 | [天气图标 16°C]
  const topBar = leftCol.addStack();
  topBar.layoutHorizontally();
  topBar.centerAlignContent();

  const monthText = topBar.addText(`${now.getMonth() + 1}月`);
  monthText.font = Font.semiboldSystemFont(M.monthSize);
  monthText.textColor = THEME.month;
  monthText.lineLimit = 1;
  monthText.minimumScaleFactor = 0.75;
  if (CONFIG.tapUrls.dateHeader) {
    monthText.url = CONFIG.tapUrls.dateHeader;
  }

  topBar.addSpacer(M.topGap1);

  const yearText = topBar.addText(`${now.getFullYear()}`);
  yearText.font = Font.regularSystemFont(M.yearSize);
  yearText.textColor = THEME.year;
  yearText.lineLimit = 1;
  yearText.minimumScaleFactor = 0.8;
  if (CONFIG.tapUrls.dateHeader) {
    yearText.url = CONFIG.tapUrls.dateHeader;
  }

  topBar.addSpacer(M.topGap2);

  const sepText = topBar.addText("|");
  sepText.font = Font.lightSystemFont(M.sepSize);
  sepText.textColor = THEME.divider;
  sepText.lineLimit = 1;

  topBar.addSpacer(M.topGap2);

  // 天气独立点击区（图标 + 温度）
  const weatherStack = topBar.addStack();
  weatherStack.layoutHorizontally();
  weatherStack.centerAlignContent();
  if (CONFIG.tapUrls.weather) {
    weatherStack.url = CONFIG.tapUrls.weather;
  }

  const symbol = SFSymbol.named(weather.symbol) || SFSymbol.named("cloud.fill");
  symbol.applyFont(Font.mediumSystemFont(M.iconSize - 1));
  const weatherImg = weatherStack.addImage(symbol.image);
  weatherImg.imageSize = new Size(M.iconSize, M.iconSize);
  weatherImg.tintColor = weather.color;

  weatherStack.addSpacer(M.topGapIcon);

  const tempUnitChar = CONFIG.tempUnit === "fahrenheit" ? "°F" : "°C";
  const tempStr =
    weather.temp !== null ? `${Math.round(weather.temp)}${tempUnitChar}` : `--${tempUnitChar}`;
  const tempText = weatherStack.addText(tempStr);
  tempText.font = Font.mediumSystemFont(M.tempSize);
  tempText.textColor = THEME.temp;
  tempText.lineLimit = 1;
  tempText.minimumScaleFactor = 0.8;

  // 把剩余水平空间留在 topBar 末尾，确保 leftCol 吃满可用宽度
  topBar.addSpacer();

  leftCol.addSpacer(M.gapTopToEvents);

  // 2. Events 标题
  const eventsHeader = leftCol.addText(CONFIG.eventsTitle);
  eventsHeader.font = Font.boldSystemFont(M.eventsHeaderSize);
  eventsHeader.textColor = THEME.eventsHeader;
  eventsHeader.lineLimit = 1;
  if (CONFIG.tapUrls.eventsHeader) {
    eventsHeader.url = CONFIG.tapUrls.eventsHeader;
  }

  leftCol.addSpacer(M.gapHeaderToEvent);

  // 3. 日程与提醒混排列表（最多 2 条；若含提醒条目则自动统一左对齐基准线）
  if (items.length === 0) {
    addEmptyEventsHint(leftCol, M);
  } else {
    const hasReminderInList = items.some((it) => it.kind === "reminder");
    addAgendaRow(leftCol, items[0], THEME.event1FallbackBar, M, hasReminderInList);
    if (items[1]) {
      leftCol.addSpacer(M.gapBetweenEvents);
      addAgendaRow(leftCol, items[1], THEME.event2FallbackBar, M, hasReminderInList);
    }
  }

  upperRow.addSpacer(2);

  // 右侧列：1:1 还原原图超大日期数字（约占高 56%、宽 36%，紧贴右侧并与顶部错落对齐）
  const rightCol = upperRow.addStack();
  rightCol.layoutVertically();
  rightCol.setPadding(M.dayTopOffset, 0, 0, 0);
  if (CONFIG.tapUrls.bigDay) {
    rightCol.url = CONFIG.tapUrls.bigDay;
  }

  const bigDay = renderBigDayImage(`${now.getDate()}`, M.dayFontSize);
  const dayImg = rightCol.addImage(bigDay.image);
  dayImg.imageSize = new Size(bigDay.width, bigDay.height);
  dayImg.tintColor = THEME.bigDay;

  w.addSpacer();

  // ---------- 下半区：周一 ~ 周日 一周日历条（方案 A2：同心圆角托底 + 星期右上角日程/提醒点） ----------
  addWeekStrip(w, now, M, weekEventDays, weekReminderDays);

  return w;
}

// ==================== 日程 / 提醒混排行组件 ====================
function addAgendaRow(parentStack, item, fallbackColor, M, alignForCircle) {
  const row = parentStack.addStack();
  row.layoutHorizontally();
  row.centerAlignContent();

  if (item.tapUrl) {
    row.url = item.tapUrl;
  }

  const accentColor =
    CONFIG.useCalendarColor && item.calendarColor
      ? item.calendarColor
      : item.kind === "reminder"
        ? item.isUrgent
          ? THEME.liveBadge
          : THEME.reminderAccent
        : fallbackColor;

  if (item.kind === "reminder") {
    // 提醒事项：空心圆圈 ○，与日程竖条一眼区分
    const iconBox = row.addStack();
    iconBox.layoutHorizontally();
    iconBox.centerAlignContent();
    iconBox.size = new Size(11, M.eventBarH);
    const circleSym = SFSymbol.named("circle");
    circleSym.applyFont(Font.semiboldSystemFont(10));
    const circleImg = iconBox.addImage(circleSym.image);
    circleImg.imageSize = new Size(10, 10);
    circleImg.tintColor = accentColor;
  } else if (alignForCircle) {
    // 与提醒圆圈同列混排时，竖条居中在等宽 11pt 槽内，保证两行文字左缘完全对齐
    const barBox = row.addStack();
    barBox.layoutHorizontally();
    barBox.centerAlignContent();
    barBox.size = new Size(11, M.eventBarH);
    const padL = barBox.addStack();
    padL.size = new Size(4.25, 1);
    const bar = barBox.addStack();
    bar.size = new Size(2.5, M.eventBarH);
    bar.cornerRadius = 1.25;
    bar.backgroundColor = accentColor;
  } else {
    // 纯日程展示时竖条紧贴左侧边缘
    const bar = row.addStack();
    bar.size = new Size(2.5, M.eventBarH);
    bar.cornerRadius = 1.25;
    bar.backgroundColor = accentColor;
  }

  row.addSpacer(6);

  const textCol = row.addStack();
  textCol.layoutVertically();

  const title = textCol.addText(item.title || "(无标题)");
  title.font = Font.regularSystemFont(M.eventTitleSize);
  title.textColor = THEME.eventTitle;
  title.lineLimit = 1;

  textCol.addSpacer(1);

  const time = textCol.addText(item.timeText);
  time.font = Font.regularSystemFont(M.eventTimeSize);
  time.textColor = item.isUrgent ? THEME.liveBadge : THEME.eventTime;
  time.lineLimit = 1;

  row.addSpacer();
}

function addEmptyEventsHint(parentStack, M) {
  const row = parentStack.addStack();
  row.layoutHorizontally();
  row.centerAlignContent();
  if (CONFIG.tapUrls.eventFallback) {
    row.url = CONFIG.tapUrls.eventFallback;
  }

  const bar = row.addStack();
  bar.size = new Size(2.5, M.eventBarH);
  bar.cornerRadius = 1.25;
  bar.backgroundColor = THEME.emptyBar;

  row.addSpacer(6);

  const textCol = row.addStack();
  textCol.layoutVertically();

  const title = textCol.addText("近期暂无日程");
  title.font = Font.regularSystemFont(M.eventTitleSize);
  title.textColor = THEME.eventTime;
  title.lineLimit = 1;

  textCol.addSpacer(1);

  const sub = textCol.addText("点击打开日历添加");
  sub.font = Font.regularSystemFont(M.eventTimeSize);
  sub.textColor = THEME.eventTime;
  sub.lineLimit = 1;
}

// ==================== 底部一周日历条（方案 A2） ====================
function addWeekStrip(widget, now, M, weekEventDays, weekReminderDays) {
  const weekLabels = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"];
  const dayOffsetFromMon = (now.getDay() + 6) % 7; // 周一=0 ... 周日=6
  const monday = new Date(now.getFullYear(), now.getMonth(), now.getDate() - dayOffsetFromMon);

  const weekRow = widget.addStack();
  weekRow.layoutHorizontally();
  weekRow.centerAlignContent();
  if (CONFIG.showWeekTray) {
    const isGlass = CONFIG.glassStyle && CONFIG.glassStyle !== "off";
    // 严格保留原本托底配色（#2C2C2E / #F2F2F7），仅在开启玻璃模式时补一圈极细边缘高光
    weekRow.backgroundColor = THEME.weekTrayBg;
    weekRow.cornerRadius = M.weekTrayRadius;
    if (isGlass) {
      weekRow.borderWidth = 0.5;
      weekRow.borderColor = THEME.weekTrayGlassBorder;
    }
    weekRow.setPadding(M.weekTrayPadTop, M.weekTrayPadH, M.weekTrayPadBottom, M.weekTrayPadH);
  } else {
    weekRow.setPadding(0, 4, 0, 4);
  }

  // 精确对齐「周x」与下方日期胶囊中心（Scriptable VStack 默认左对齐，需按实际字宽补偿偏移）
  const pillHPad2 = 5.5;
  const estLabelW = M.weekLabelSize * 1.99;
  const estPillW = M.weekNumSize * 1.18 + pillHPad2 * 2;
  const labelLeftOffset = Math.max(0, (estPillW - estLabelW) / 2);

  for (let i = 0; i < 7; i++) {
    if (i > 0) weekRow.addSpacer();

    const date = new Date(monday.getFullYear(), monday.getMonth(), monday.getDate() + i);
    const isToday = isSameDay(date, now);
    const isWeekend = i >= 5;
    const key = dateKey(date);
    const hasEvent = CONFIG.showWeekEventDots && weekEventDays.has(key);
    const hasReminder = CONFIG.showWeekEventDots && weekReminderDays.has(key);

    // 7 列统一紧凑宽度（与内容宽度贴合），保证周一与周日在托底左右完全对称
    const col = weekRow.addStack();
    col.layoutVertically();
    col.centerAlignContent();
    col.size = new Size(M.weekColW, 0);
    if (CONFIG.tapUrls.weekDayJumpToDate) {
      col.url = calshowUrlForDate(date);
    }

    // 星期标签 + 右上角角标点（有日程亮蓝点，仅有提醒亮橙点）
    const labelRow = col.addStack();
    labelRow.layoutHorizontally();
    labelRow.topAlignContent();

    if (labelLeftOffset > 0) {
      const leftShift = labelRow.addStack();
      leftShift.size = new Size(labelLeftOffset, 1);
    }

    const labelText = labelRow.addText(weekLabels[i]);
    labelText.font = isToday
      ? Font.semiboldSystemFont(M.weekLabelSize)
      : Font.mediumSystemFont(M.weekLabelSize);
    labelText.textColor = isToday
      ? THEME.weekdayToday
      : CONFIG.dimWeekend && isWeekend
        ? THEME.weekend
        : THEME.weekday;
    labelText.centerAlignText();
    labelText.lineLimit = 1;

    if (CONFIG.showWeekEventDots) {
      labelRow.addSpacer(1.5);
      const dot = labelRow.addStack();
      dot.size = new Size(3.5, 3.5);
      dot.cornerRadius = 1.75;
      if (hasEvent) {
        dot.backgroundColor = THEME.eventDot;
      } else if (hasReminder) {
        dot.backgroundColor = THEME.reminderDot;
      }
    }

    col.addSpacer(M.weekInnerGap);

    // 日期数字（1位数和2位数采用精确内边距，保证胶囊总宽一致、与上方「周x」死死居中对齐）
    const numWrap = col.addStack();
    numWrap.layoutHorizontally();
    numWrap.centerAlignContent();
    const dNum = date.getDate();
    const hPad = dNum === 1 ? 10 : dNum < 10 ? 9 : pillHPad2;
    numWrap.setPadding(1.5, hPad, 1.5, hPad);
    numWrap.cornerRadius = 5.5;
    if (isToday) {
      numWrap.backgroundColor = THEME.todayBg;
    }

    const numText = numWrap.addText(`${dNum}`);
    numText.font = isToday
      ? Font.semiboldSystemFont(M.weekNumSize)
      : Font.mediumSystemFont(M.weekNumSize);
    numText.textColor = isToday
      ? THEME.todayText
      : CONFIG.dimWeekend && isWeekend
        ? THEME.dateWeekend
        : THEME.date;
    numText.centerAlignText();
    numText.lineLimit = 1;
  }
}

// ==================== 读取系统日历日程 + 提醒事项（混排融合） ====================
async function fetchAgendaData(now, limit) {
  const weekEventDays = new Set();
  const weekReminderDays = new Set();
  const merged = [];

  const dayOffsetFromMon = (now.getDay() + 6) % 7;
  const weekStart = new Date(now.getFullYear(), now.getMonth(), now.getDate() - dayOffsetFromMon, 0, 0, 0);
  const weekEnd = new Date(weekStart.getFullYear(), weekStart.getMonth(), weekStart.getDate() + 6, 23, 59, 59);
  const lookAheadEnd = new Date(now.getTime() + CONFIG.lookAheadDays * 24 * 60 * 60 * 1000);
  const queryEnd = lookAheadEnd > weekEnd ? lookAheadEnd : weekEnd;
  const todayStart = new Date(now.getFullYear(), now.getMonth(), now.getDate(), 0, 0, 0);

  // 1. 读取日历日程
  try {
    let calendars = [];
    if (CONFIG.calendarNames && CONFIG.calendarNames.length > 0) {
      const allCals = await Calendar.forEvents();
      calendars = allCals.filter((c) => CONFIG.calendarNames.includes(c.title));
    }

    const rawEvents =
      calendars.length > 0
        ? await CalendarEvent.between(weekStart, queryEnd, calendars)
        : await CalendarEvent.between(weekStart, queryEnd);

    for (const ev of rawEvents) {
      // 标记本周日程角标
      if (ev.endDate >= weekStart && ev.startDate <= weekEnd) {
        const startDay = new Date(Math.max(ev.startDate.getTime(), weekStart.getTime()));
        const endDay = new Date(
          Math.min(ev.endDate.getTime() - (ev.isAllDay ? 1000 : 0), weekEnd.getTime())
        );
        const cursor = new Date(startDay.getFullYear(), startDay.getMonth(), startDay.getDate());
        const last = new Date(endDay.getFullYear(), endDay.getMonth(), endDay.getDate());
        while (cursor <= last) {
          weekEventDays.add(dateKey(cursor));
          cursor.setDate(cursor.getDate() + 1);
        }
      }

      if (ev.endDate > now) {
        const isOngoing = !ev.isAllDay && ev.startDate <= now && ev.endDate > now;
        merged.push({
          kind: "event",
          title: ev.title,
          timeText: formatEventTime(ev, now, isOngoing),
          isUrgent: isOngoing,
          isOverdue: false,
          sortTime: ev.startDate.getTime(),
          calendarColor: ev.calendar ? ev.calendar.color : null,
          tapUrl: CONFIG.tapUrls.eventJumpToDate
            ? calshowUrlForDate(ev.startDate)
            : CONFIG.tapUrls.eventFallback,
        });
      }
    }
  } catch (err) {
    console.warn("读取日历失败（请检查 Scriptable 日历权限）: " + err);
  }

  // 2. 读取未完成提醒事项（Reminders）
  if (CONFIG.showReminders) {
    try {
      let reminderCals = [];
      if (CONFIG.reminderListNames && CONFIG.reminderListNames.length > 0) {
        const allRemCals = await Calendar.forReminders();
        reminderCals = allRemCals.filter((c) => CONFIG.reminderListNames.includes(c.title));
      }

      const rawReminders =
        reminderCals.length > 0
          ? await Reminder.allIncomplete(reminderCals)
          : await Reminder.allIncomplete();

      for (const rem of rawReminders) {
        const due = rem.dueDate;
        if (!due) {
          if (!CONFIG.includeUndatedReminders) continue;
          merged.push({
            kind: "reminder",
            title: rem.title,
            timeText: "待办事项",
            isUrgent: false,
            isOverdue: false,
            sortTime: Number.MAX_SAFE_INTEGER,
            calendarColor: rem.calendar ? rem.calendar.color : null,
            tapUrl: CONFIG.tapUrls.reminder,
          });
          continue;
        }

        // 标记本周提醒角标（橙点）
        if (due >= weekStart && due <= weekEnd) {
          weekReminderDays.add(dateKey(due));
        }

        if (due > lookAheadEnd) continue;

        const isOverdue = rem.dueDateIncludesTime ? due < now : due < todayStart;
        merged.push({
          kind: "reminder",
          title: rem.title,
          timeText: formatReminderTime(rem, now, isOverdue),
          isUrgent: isOverdue,
          isOverdue,
          sortTime: due.getTime(),
          calendarColor: rem.calendar ? rem.calendar.color : null,
          tapUrl: CONFIG.tapUrls.reminder,
        });
      }
    } catch (err) {
      console.warn("读取提醒事项失败（请首次在 Scriptable 内运行并授权提醒事项权限）: " + err);
    }
  }

  // 排序：已过期未完成提醒优先置顶，其余按时间先后混排
  merged.sort((a, b) => {
    if (a.isOverdue !== b.isOverdue) return a.isOverdue ? -1 : 1;
    return a.sortTime - b.sortTime;
  });

  return {
    items: merged.slice(0, limit),
    weekEventDays,
    weekReminderDays,
  };
}

function formatReminderTime(rem, now, isOverdue) {
  const d = rem.dueDate;
  const mmdd = `${pad2(d.getMonth() + 1)}/${pad2(d.getDate())}`;
  const hm = rem.dueDateIncludesTime ? ` ${pad2(d.getHours())}:${pad2(d.getMinutes())}` : "";

  if (!CONFIG.smartTimeFormat) {
    return isOverdue ? `已过期 · ${mmdd}${hm}` : `${mmdd}${hm || " 待办"}`;
  }

  if (isOverdue) {
    return `已过期 · ${mmdd}${hm}`;
  }

  const tomorrow = new Date(now.getFullYear(), now.getMonth(), now.getDate() + 1);
  let dayLabel = mmdd;
  if (isSameDay(d, now)) dayLabel = "今天";
  else if (isSameDay(d, tomorrow)) dayLabel = "明天";

  return rem.dueDateIncludesTime ? `${dayLabel}${hm}` : `${dayLabel} · 待办`;
}

function dateKey(d) {
  return `${d.getFullYear()}-${pad2(d.getMonth() + 1)}-${pad2(d.getDate())}`;
}

function formatEventTime(event, now, isOngoing) {
  const s = event.startDate;
  const e = event.endDate;
  const mmdd = `${pad2(s.getMonth() + 1)}/${pad2(s.getDate())}`;

  if (!CONFIG.smartTimeFormat) {
    if (event.isAllDay) return `${mmdd} 00:00-23:59`;
    return `${mmdd} ${pad2(s.getHours())}:${pad2(s.getMinutes())}-${pad2(e.getHours())}:${pad2(e.getMinutes())}`;
  }

  const tomorrow = new Date(now.getFullYear(), now.getMonth(), now.getDate() + 1);
  let dayLabel = mmdd;
  if (isSameDay(s, now)) dayLabel = "今天";
  else if (isSameDay(s, tomorrow)) dayLabel = "明天";

  if (event.isAllDay) {
    return `${dayLabel} 全天`;
  }

  const range = `${pad2(s.getHours())}:${pad2(s.getMinutes())}-${pad2(e.getHours())}:${pad2(e.getMinutes())}`;
  return isOngoing ? `进行中 · ${range}` : `${dayLabel} ${range}`;
}

function isSameDay(a, b) {
  return (
    a.getFullYear() === b.getFullYear() &&
    a.getMonth() === b.getMonth() &&
    a.getDate() === b.getDate()
  );
}

function pad2(n) {
  return String(n).padStart(2, "0");
}

// Apple 日历精准跳转 URL（Apple 参考纪元 2001-01-01）
function calshowUrlForDate(date) {
  const noon = new Date(date.getFullYear(), date.getMonth(), date.getDate(), 12, 0, 0);
  const appleEpochSeconds = Math.floor(noon.getTime() / 1000) - 978307200;
  return `calshow:${appleEpochSeconds}`;
}

// ==================== 获取实时天气（带本地缓存 + 参数支持） ====================
function parseWidgetParamCoords() {
  const param = (args.widgetParameter || "").trim();
  if (!param) return null;
  const parts = param.split(/[,，\s]+/).map(Number);
  if (parts.length >= 2 && !Number.isNaN(parts[0]) && !Number.isNaN(parts[1])) {
    return { lat: parts[0], lon: parts[1] };
  }
  return null;
}

async function fetchWeather() {
  const fm = FileManager.local();
  const cachePath = fm.joinPath(fm.cacheDirectory(), "cal_weather_widget_cache.json");
  let cache = null;

  if (fm.fileExists(cachePath)) {
    try {
      cache = JSON.parse(fm.readString(cachePath));
    } catch (_) {}
  }

  // 缓存有效则直接复用
  if (
    cache &&
    cache.timestamp &&
    Date.now() - cache.timestamp < CONFIG.weatherCacheMinutes * 60 * 1000
  ) {
    return buildWeatherResult(cache.temp, cache.code, cache.isDay);
  }

  try {
    let coords = parseWidgetParamCoords() || CONFIG.fixedLocation;
    if (!coords) {
      try {
        Location.setAccuracyToThreeKilometers();
        const loc = await Location.current();
        coords = { lat: loc.latitude, lon: loc.longitude };
      } catch (locErr) {
        if (cache && cache.coords) {
          coords = cache.coords;
        } else {
          throw locErr;
        }
      }
    }

    const url =
      `https://api.open-meteo.com/v1/forecast` +
      `?latitude=${coords.lat}&longitude=${coords.lon}` +
      `&current=temperature_2m,weather_code,is_day` +
      `&temperature_unit=${CONFIG.tempUnit}` +
      `&timezone=auto`;

    const req = new Request(url);
    req.timeoutInterval = 8;
    const data = await req.loadJSON();

    const temp = data.current.temperature_2m;
    const code = data.current.weather_code;
    const isDay = data.current.is_day === 1;

    fm.writeString(
      cachePath,
      JSON.stringify({ timestamp: Date.now(), coords, temp, code, isDay })
    );
    return buildWeatherResult(temp, code, isDay);
  } catch (err) {
    console.warn("获取天气失败，回退缓存: " + err);
    if (cache) {
      return buildWeatherResult(cache.temp, cache.code, cache.isDay);
    }
    return buildWeatherResult(null, 2, true);
  }
}

function buildWeatherResult(temp, code, isDay) {
  const info = wmoCodeInfo(code, isDay);
  const color = CONFIG.semanticWeatherColor ? info.color : new Color("#FED120");
  return { temp, symbol: info.symbol, color };
}

function wmoCodeInfo(code, isDay) {
  const sunGold = dynColor("#F5B800", "#FFD60A");
  const moonBlue = dynColor("#5E5CE6", "#7D7AFF");
  const cloudGray = dynColor("#8E8E93", "#AEAEB2");
  const rainBlue = dynColor("#2E90FA", "#5AC8FA");
  const stormAmber = dynColor("#FF9500", "#FF9F0A");

  if (code === 0) {
    return isDay
      ? { symbol: "sun.max.fill", color: sunGold }
      : { symbol: "moon.stars.fill", color: moonBlue };
  }
  if (code === 1 || code === 2) {
    return isDay
      ? { symbol: "cloud.sun.fill", color: sunGold }
      : { symbol: "cloud.moon.fill", color: moonBlue };
  }
  if (code === 3) return { symbol: "cloud.fill", color: cloudGray };
  if (code === 45 || code === 48) return { symbol: "cloud.fog.fill", color: cloudGray };
  if (code >= 51 && code <= 57) return { symbol: "cloud.drizzle.fill", color: rainBlue };
  if ((code >= 61 && code <= 65) || (code >= 80 && code <= 82)) {
    return { symbol: "cloud.rain.fill", color: rainBlue };
  }
  if (code === 66 || code === 67) return { symbol: "cloud.sleet.fill", color: rainBlue };
  if ((code >= 71 && code <= 77) || code === 85 || code === 86) {
    return { symbol: "cloud.snow.fill", color: rainBlue };
  }
  if (code >= 95 && code <= 99) return { symbol: "cloud.bolt.rain.fill", color: stormAmber };
  return { symbol: "cloud.fill", color: cloudGray };
}
