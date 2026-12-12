<template>
  <div :class="['weekly-deadline-calendar-card', { 'is-doc': eventType === 'doc', 'is-announce': eventType === 'announce' }]">
    <div class="wdc-header">
      <div class="wdc-title-group">
        <span class="wdc-icon-wrap">
          <Calendar :size="17" :stroke-width="2" />
        </span>
        <h3 class="wdc-title">{{ CALENDAR_TITLE[eventType] }}</h3>
        <span class="wdc-range-badge">{{ weekData.weekRangeText }}</span>
        <span v-if="weekData.todayClosingCount > 0" class="wdc-urgent-pill">
          {{ eventType === 'announce' ? '오늘 발표' : '오늘 마감' }} {{ weekData.todayClosingCount }}개교
        </span>
        <span v-else-if="weekData.bars.length > 0" class="wdc-count-pill">
          {{ weekData.bars.length }}건
        </span>
      </div>

      <div class="wdc-controls">
        <div v-if="typeOptions.length > 1" class="wdc-seg-group" role="group" aria-label="캘린더 일정 구분">
          <button
            v-for="t in typeOptions"
            :key="t"
            type="button"
            :class="['wdc-seg-btn', { active: eventType === t }]"
            @click="eventType = t"
          ><span :class="['wdc-seg-dot', `is-${t}`]" aria-hidden="true"></span>{{ EVENT_TYPE_LABEL[t] }}</button>
        </div>

        <div :class="['wdc-univ-select-wrap', { 'is-active': !!selectedUniv }]">
          <School :size="13" :stroke-width="2.1" class="wdc-univ-select-icon" />
          <select
            v-model="selectedUniv"
            class="wdc-univ-select"
            aria-label="학교 선택"
            title="학교를 선택하면 해당 학교 일정만 표시합니다"
          >
            <option value="">전체 학교 ({{ guideUnivOptions.length }})</option>
            <option v-for="u in guideUnivOptions" :key="u.univ" :value="u.univ">
              {{ u.label }}
            </option>
          </select>
          <button
            v-if="selectedUniv"
            type="button"
            class="wdc-univ-clear-btn"
            title="학교 선택 해제"
            aria-label="학교 선택 해제"
            @click="selectedUniv = ''"
          >
            <X :size="12" :stroke-width="2.4" />
          </button>
        </div>

        <div class="wdc-week-nav">
          <button
            type="button"
            class="wdc-nav-btn"
            @click="weekOffset--"
            title="이전 주"
            aria-label="이전 주"
          >
            <ChevronLeft :size="14" :stroke-width="2.2" />
          </button>
          <button
            type="button"
            :class="['wdc-today-btn', { active: weekOffset === 0 }]"
            @click="weekOffset = 0"
          >이번주</button>
          <button
            type="button"
            class="wdc-nav-btn"
            @click="weekOffset++"
            title="다음 주"
            aria-label="다음 주"
          >
            <ChevronRight :size="14" :stroke-width="2.2" />
          </button>
        </div>

        <button
          type="button"
          class="wdc-collapse-btn"
          @click="isCollapsed = !isCollapsed"
          :title="isCollapsed ? '캘린더 펼치기' : '캘린더 접기'"
        >
          <span>{{ isCollapsed ? '펼치기' : '접기' }}</span>
          <ChevronDown
            :size="13"
            :stroke-width="2.2"
            :style="{ transform: isCollapsed ? 'rotate(0deg)' : 'rotate(180deg)', transition: 'transform 0.15s ease' }"
          />
        </button>
      </div>
    </div>

    <template v-if="!isCollapsed">
      <div class="wdc-grid-scroll">
        <div class="wdc-grid-board">
          <!-- 요일 & 날짜 7열 헤더 -->
          <div class="wdc-days-header">
            <div
              v-for="day in weekData.weekDays"
              :key="day.key"
              :class="['wdc-day-col-head', {
                'is-sun': day.isSunday,
                'is-sat': day.isSaturday,
                'is-today': day.isToday
              }]"
            >
              <span class="wdc-weekday-label">{{ day.weekday }}</span>
              <span class="wdc-date-num">{{ day.shortDate }}</span>
            </div>
          </div>

          <!-- 7열 스팬 일정 바 영역 -->
          <div v-if="weekData.bars.length === 0" class="wdc-empty-week">
            {{
              selectedUniv
                ? `${selectedUniv}의 ${EVENT_TYPE_LABEL[eventType]} 일정이 이 주에 없습니다.`
                : `이 주에 예정된 ${EVENT_TYPE_LABEL[eventType]} 일정이 없습니다.`
            }}
          </div>
          <div v-else class="wdc-bars-stage">
            <div class="wdc-bg-cols" aria-hidden="true">
              <div
                v-for="day in weekData.weekDays"
                :key="`bg-${day.key}`"
                :class="['wdc-bg-col', { 'is-today': day.isToday, 'is-weekend': day.isSunday || day.isSaturday }]"
              ></div>
            </div>

            <div class="wdc-bars-grid">
              <button
                v-for="(bar, idx) in weekData.bars"
                :key="bar.key"
                type="button"
                :class="['wdc-event-bar', 'is-clickable', `is-${bar.status}`, {
                  'cont-left': bar.continuesLeft,
                  'cont-right': bar.continuesRight
                }]"
                :style="{ gridColumn: `${bar.startCol} / span ${bar.span}`, gridRow: idx + 1 }"
                :title="bar.tooltip"
                @click="selectedUniv = selectedUniv === bar.guideUniv ? '' : bar.guideUniv"
              >
                <span v-if="bar.continuesLeft" class="wdc-cont-arrow" aria-hidden="true">‹</span>
                <span v-if="bar.appliedCount > 0 && eventType !== 'announce'" class="wdc-applied-chip" :title="`지원 학생 ${bar.appliedCount}명`">
                  <Check :size="10" :stroke-width="3" />
                  <span>{{ showAppliedCount ? `지원 ${bar.appliedCount}` : '지원' }}</span>
                </span>
                <span class="wdc-bar-label">{{ bar.displayLabel }}</span>
                <span v-if="bar.deadlineTag" :class="['wdc-deadline-tag', `is-${bar.status}`]">
                  {{ bar.deadlineTag }}
                </span>
                <span v-if="bar.continuesRight" class="wdc-cont-arrow" aria-hidden="true">›</span>
              </button>
            </div>
          </div>
        </div>
      </div>

      <!-- 선택한 학교의 전체 일정 요약 -->
      <div v-if="selectedUniv && visibleUnivEvents.length > 0" class="wdc-univ-timeline">
        <span class="wdc-univ-timeline-title">{{ selectedUnivShort }} 전체 일정</span>
        <button
          v-for="ev in visibleUnivEvents"
          :key="ev.key"
          type="button"
          :class="['wdc-univ-ev', `is-${ev.status}`, { 'is-current-type': ev.type === eventType }]"
          :title="`${ev.label} 주간으로 이동`"
          @click="jumpToEvent(ev)"
        >
          <span class="wdc-univ-ev-label">{{ ev.label }}</span>
          <span class="wdc-univ-ev-date">{{ ev.rangeText }}</span>
          <span class="wdc-univ-ev-dday">{{ ev.ddayText }}</span>
        </button>
      </div>
    </template>
  </div>
</template>

<script setup>
import { ref, computed, watch, onMounted, onActivated, onUnmounted } from 'vue'
import { Calendar, ChevronLeft, ChevronRight, ChevronDown, Check, School, X } from 'lucide-vue-next'
import { RECRUIT_GUIDES_2027 } from '../data/recruitGuides2027'

const props = defineProps({
  // { [DB 대학명]: 지원 학생 수 } — 캘린더 바에 "지원 N" 칩으로 표시
  appliedCountByUniv: {
    type: Object,
    default: () => ({})
  },
  // false면 "지원 N" 대신 "지원"만 표시 (한 학생 기준 화면용)
  showAppliedCount: {
    type: Boolean,
    default: true
  },
  // 'apply' | 'doc' 로 지정하면 해당 일정만 고정 표시 (구분 토글 숨김)
  type: {
    type: String,
    default: '',
    validator: v => ['', 'apply', 'doc'].includes(v)
  }
})

// 화면별로 전환 가능한 일정 구분: 원서접수 화면은 원서접수만, 서류제출 화면은 서류제출 + 합격발표 탭
const typeOptions = computed(() => {
  if (props.type === 'apply') return ['apply']
  if (props.type === 'doc') return ['doc', 'announce']
  return ['apply', 'doc', 'announce']
})

const KST_OFFSET_MS = 9 * 3600000
const DAY_MS = 86400000
const WEEKDAYS_KO = ['일', '월', '화', '수', '목', '금', '토']
const EVENT_TYPE_LABEL = { apply: '원서접수', doc: '서류제출', announce: '합격발표', final: '최종등록' }
const CALENDAR_TITLE = { apply: '주간 원서접수 캘린더', doc: '주간 서류제출 캘린더', announce: '주간 합격발표 캘린더' }

const weekOffset = ref(0)
const eventType = ref(typeOptions.value[0]) // 'apply' | 'doc' | 'announce'
const selectedUniv = ref('')
const isCollapsed = ref(false)
const nowMs = ref(Date.now())
let clockTimer = null

const PARSED_GUIDES = RECRUIT_GUIDES_2027.map((item, tierIndex) => ({
  id: item.id,
  univ: item.univ,
  portal: item.portal,
  applyPeriod: item.applyPeriod,
  docPeriod: item.docPeriod,
  tierIndex,
  parsedEvents: [
    ...(item.scheduleEvents || []).map(ev => ({
      type: ev.type,
      label: ev.label,
      startMs: Date.parse(ev.start),
      endMs: Date.parse(ev.end)
    })),
    // 합격발표는 하루짜리 일정: 시각이 있으면 그 시각, 없으면 그날 하루 전체로 취급
    ...(item.announceEvents || []).map(ev => {
      const dayStartMs = Date.parse(`${ev.date}T00:00:00+09:00`)
      const atMs = ev.time ? Date.parse(`${ev.date}T${ev.time}:00+09:00`) : dayStartMs
      return {
        type: 'announce',
        label: ev.label,
        time: ev.time || '',
        startMs: atMs,
        endMs: ev.time ? atMs : dayStartMs + DAY_MS - 60000
      }
    })
  ].filter(ev => !Number.isNaN(ev.startMs) && !Number.isNaN(ev.endMs))
}))

function formatUnivShort(univName) {
  return String(univName || '')
    .replace('한국외국어대학교', '한국외대')
    .replace(/대학교/g, '대')
}

const guideUnivOptions = [...PARSED_GUIDES]
  .map(g => ({ univ: g.univ, label: formatUnivShort(g.univ) }))
  .sort((a, b) => a.label.localeCompare(b.label, 'ko'))

const selectedUnivShort = computed(() => formatUnivShort(selectedUniv.value))

// 가이드 대학명(예: "홍익대학교(서울·세종)", "단국대학교") ↔ DB 대학명(예: "홍익대학교(서울)") 매칭
function matchesGuideUniv(guideUniv, dbUniv) {
  if (!guideUniv || !dbUniv) return false
  if (guideUniv === dbUniv) return true
  const campusMatch = guideUniv.match(/^(.+?)\(([^)]+)\)$/)
  if (campusMatch) {
    const base = campusMatch[1].trim()
    return campusMatch[2].split('·').map(c => c.trim()).some(c => dbUniv === `${base}(${c})`)
  }
  return dbUniv.startsWith(`${guideUniv}(`)
}

function appliedCountForGuide(guideUniv) {
  let total = 0
  for (const [dbUniv, count] of Object.entries(props.appliedCountByUniv || {})) {
    if (matchesGuideUniv(guideUniv, dbUniv)) total += Number(count) || 0
  }
  return total
}

function toKstDayUtcMs(ms) {
  const d = new Date(ms + KST_OFFSET_MS)
  return Date.UTC(d.getUTCFullYear(), d.getUTCMonth(), d.getUTCDate())
}

function formatKstClock(ms) {
  const d = new Date(ms + KST_OFFSET_MS)
  const hh = d.getUTCHours()
  const mm = d.getUTCMinutes()
  if (hh === 23 && mm === 59) return ''
  return `${String(hh).padStart(2, '0')}:${String(mm).padStart(2, '0')}`
}

function formatKstShortDate(ms) {
  const d = new Date(ms + KST_OFFSET_MS)
  return `${d.getUTCMonth() + 1}.${d.getUTCDate()}(${WEEKDAYS_KO[d.getUTCDay()]})`
}

function todayKstUtcMs() {
  return toKstDayUtcMs(nowMs.value)
}

function currentSundayUtcMs() {
  const today = todayKstUtcMs()
  return today - new Date(today).getUTCDay() * DAY_MS
}

const weekData = computed(() => {
  const now = nowMs.value
  const todayUtcMs = todayKstUtcMs()
  const sundayUtcMs = currentSundayUtcMs() + weekOffset.value * 7 * DAY_MS

  const weekDays = []
  for (let i = 0; i < 7; i++) {
    const dayUtcMs = sundayUtcMs + i * DAY_MS
    const d = new Date(dayUtcMs)
    const monthNum = d.getUTCMonth() + 1
    const dayNum = d.getUTCDate()
    weekDays.push({
      key: `${d.getUTCFullYear()}-${monthNum}-${dayNum}`,
      weekday: WEEKDAYS_KO[i],
      year: d.getUTCFullYear(),
      shortDate: `${monthNum}.${dayNum}`,
      isSunday: i === 0,
      isSaturday: i === 6,
      isToday: dayUtcMs === todayUtcMs
    })
  }

  const firstDay = weekDays[0]
  const lastDay = weekDays[6]
  const weekRangeText = firstDay.year === lastDay.year
    ? `${firstDay.year}. ${firstDay.shortDate}.(${firstDay.weekday}) ~ ${lastDay.shortDate}.(${lastDay.weekday})`
    : `${firstDay.year}. ${firstDay.shortDate}.(${firstDay.weekday}) ~ ${lastDay.year}. ${lastDay.shortDate}.(${lastDay.weekday})`

  const evType = eventType.value
  const bars = []
  let todayClosingCount = 0

  for (const guide of PARSED_GUIDES) {
    if (selectedUniv.value && guide.univ !== selectedUniv.value) continue
    const appliedCount = appliedCountForGuide(guide.univ)
    const shortUniv = formatUnivShort(guide.univ)

    guide.parsedEvents.forEach((ev, evIdx) => {
      if (ev.type !== evType) return

      const evStartDayMs = toKstDayUtcMs(ev.startMs)
      const evEndDayMs = toKstDayUtcMs(ev.endMs)
      const startDiff = Math.round((evStartDayMs - sundayUtcMs) / DAY_MS)
      const endDiff = Math.round((evEndDayMs - sundayUtcMs) / DAY_MS)
      if (endDiff < 0 || startDiff > 6) return

      const clampedStart = Math.max(0, startDiff)
      const clampedEnd = Math.min(6, endDiff)
      const span = clampedEnd - clampedStart + 1
      const daysToEnd = Math.round((evEndDayMs - todayUtcMs) / DAY_MS)
      const endClock = formatKstClock(ev.endMs)
      const endDateObj = new Date(evEndDayMs)
      const endShort = `${endDateObj.getUTCMonth() + 1}.${endDateObj.getUTCDate()}`

      let status
      let deadlineTag = ''
      if (evType === 'announce') {
        if (now > ev.endMs) {
          status = 'ended'
          deadlineTag = '발표됨'
        } else if (daysToEnd <= 0) {
          status = 'today'
          deadlineTag = ev.time ? `오늘 ${ev.time}` : '오늘 발표'
          todayClosingCount++
        } else if (daysToEnd === 1) {
          status = 'tomorrow'
          deadlineTag = ev.time ? `내일 ${ev.time}` : '내일 발표'
        } else {
          status = 'upcoming'
          deadlineTag = ev.time || ''
        }
      } else if (now > ev.endMs) {
        status = 'ended'
        deadlineTag = '마감'
      } else if (daysToEnd <= 0) {
        status = 'today'
        deadlineTag = endClock ? `오늘 ${endClock}` : '오늘 마감'
        todayClosingCount++
      } else if (daysToEnd === 1) {
        status = 'tomorrow'
        deadlineTag = endClock ? `내일 ${endClock}` : '내일 마감'
      } else if (now < ev.startMs) {
        status = 'upcoming'
        deadlineTag = span >= 2 ? `~${endShort}` : ''
      } else {
        status = 'ongoing'
        deadlineTag = span >= 2 ? (endClock ? `~${endShort} ${endClock}` : `~${endShort}`) : ''
      }

      const periodStr = evType === 'apply'
        ? guide.applyPeriod
        : evType === 'doc'
          ? guide.docPeriod
          : `${formatKstShortDate(ev.startMs)} ${ev.time || '(시각 미기재)'}`
      const tooltipLines = evType === 'announce'
        ? [`${guide.univ} · ${ev.label}`, `발표: ${periodStr}`]
        : [`${guide.univ} · ${ev.label}`, `일정: ${periodStr}`, `접수처: ${guide.portal}`]
      if (appliedCount > 0 && evType !== 'announce') tooltipLines.push(`지원 학생 ${appliedCount}명`)
      tooltipLines.push(selectedUniv.value ? '클릭 시 전체 학교 보기' : '클릭 시 이 학교만 보기')

      bars.push({
        key: `${guide.id}-${evType}-${evIdx}`,
        guideUniv: guide.univ,
        appliedCount,
        startCol: clampedStart + 1,
        span,
        continuesLeft: startDiff < 0,
        continuesRight: endDiff > 6,
        status,
        displayLabel: `${shortUniv} ${ev.label}`,
        deadlineTag,
        startMs: ev.startMs,
        endMs: ev.endMs,
        tierIndex: guide.tierIndex,
        tooltip: tooltipLines.join('\n')
      })
    })
  }

  bars.sort((a, b) => {
    const aEnded = a.status === 'ended' ? 1 : 0
    const bEnded = b.status === 'ended' ? 1 : 0
    if (aEnded !== bEnded) return aEnded - bEnded
    if (a.endMs !== b.endMs) return a.endMs - b.endMs
    if (a.startMs !== b.startMs) return a.startMs - b.startMs
    return a.tierIndex - b.tierIndex
  })

  return { weekDays, weekRangeText, bars, todayClosingCount }
})

const selectedGuide = computed(() => PARSED_GUIDES.find(g => g.univ === selectedUniv.value) || null)

const selectedUnivEvents = computed(() => {
  const guide = selectedGuide.value
  if (!guide) return []
  const now = nowMs.value
  const todayUtcMs = todayKstUtcMs()
  return guide.parsedEvents
    .map((ev, idx) => {
      const daysToEnd = Math.round((toKstDayUtcMs(ev.endMs) - todayUtcMs) / DAY_MS)
      const daysToStart = Math.round((toKstDayUtcMs(ev.startMs) - todayUtcMs) / DAY_MS)
      let status
      let ddayText
      if (ev.type === 'announce') {
        if (now > ev.endMs) {
          status = 'ended'
          ddayText = '발표됨'
        } else if (daysToStart <= 0) {
          status = 'today'
          ddayText = ev.time ? `오늘 ${ev.time} 발표` : '오늘 발표'
        } else {
          status = 'upcoming'
          ddayText = `D-${daysToStart}`
        }
      } else if (now > ev.endMs) {
        status = 'ended'
        ddayText = '마감'
      } else if (now >= ev.startMs) {
        status = daysToEnd <= 1 ? 'today' : 'ongoing'
        ddayText = daysToEnd <= 0 ? '오늘 마감' : `진행중 · D-${daysToEnd}`
      } else {
        status = 'upcoming'
        ddayText = daysToStart <= 0 ? '오늘 시작' : `D-${daysToStart}`
      }
      const startText = formatKstShortDate(ev.startMs)
      const endText = formatKstShortDate(ev.endMs)
      return {
        key: `${guide.id}-${idx}`,
        type: ev.type,
        label: ev.label || EVENT_TYPE_LABEL[ev.type] || '일정',
        startMs: ev.startMs,
        status,
        ddayText,
        rangeText: startText === endText ? startText : `${startText} ~ ${endText}`
      }
    })
    .sort((a, b) => a.startMs - b.startMs)
})

// 학교 전체 일정 요약은 이 화면에서 전환 가능한 구분의 일정만 표시
const visibleUnivEvents = computed(() =>
  selectedUnivEvents.value.filter(ev => typeOptions.value.includes(ev.type)))

function weekOffsetForMs(ms) {
  const evDay = toKstDayUtcMs(ms)
  const evSunday = evDay - new Date(evDay).getUTCDay() * DAY_MS
  return Math.round((evSunday - currentSundayUtcMs()) / (7 * DAY_MS))
}

function jumpToEvent(ev) {
  if (typeOptions.value.includes(ev.type)) eventType.value = ev.type
  weekOffset.value = weekOffsetForMs(ev.startMs)
}

// 학교를 고르면 해당 학교의 (현재 구분) 다음 일정이 있는 주로 자동 이동
watch(selectedUniv, univ => {
  if (!univ) {
    weekOffset.value = 0
    return
  }
  moveToSelectedUnivNextEvent()
})

// 학교를 고른 상태에서 구분(서류제출 ↔ 합격발표)을 바꾸면 그 구분의 다음 일정 주로 이동
watch(eventType, () => {
  if (selectedUniv.value) moveToSelectedUnivNextEvent()
})

function moveToSelectedUnivNextEvent() {
  const guide = selectedGuide.value
  if (!guide) return
  const now = nowMs.value
  const sameType = guide.parsedEvents.filter(ev => ev.type === eventType.value)
  const target = sameType.find(ev => ev.endMs >= now) || sameType[sameType.length - 1]
  if (!target) return
  // 이미 이번 주에 걸쳐 있으면 이번 주 유지
  const startOffset = weekOffsetForMs(target.startMs)
  const endOffset = weekOffsetForMs(target.endMs)
  weekOffset.value = (startOffset <= 0 && endOffset >= 0) ? 0 : startOffset
}

function syncNow() {
  nowMs.value = Date.now()
}

onMounted(() => {
  clockTimer = setInterval(syncNow, 60000)
})
onActivated(syncNow)
onUnmounted(() => {
  if (clockTimer) clearInterval(clockTimer)
})
</script>

<style scoped src="../styles/WeeklyDeadlineCalendar.css"></style>
