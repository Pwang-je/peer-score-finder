<template>
  <div class="docs-guide-container">
    <!-- 1. 상단 헤더 카드 -->
    <section class="docs-header-card">
      <div class="docs-header-main">
        <div class="docs-title-row">
          <h2 class="docs-title">2027학년도 대학별 원서접수 · 제출서류 가이드</h2>
          <span class="docs-count-badge">29개교 요강 검증 (숭실대 포함)</span>
        </div>
        <p class="docs-subtitle">
          원서접수 일정·접수처부터 서류제출 대상(전원 vs 1단계), 우편·온라인 방식, 서류 우측 상·하단 기재, 파일명·블라인드 규칙까지 한 화면에서 확인합니다.
        </p>
        <p class="docs-excluded-note">{{ meta.excludedNote }}</p>
      </div>
    </section>

    <!-- 2. 3대 핵심 실수 방지 요약 배너 (접기/펼치기) -->
    <section class="alerts-banner-card">
      <div class="alerts-banner-header" @click="alertsCollapsed = !alertsCollapsed">
        <div class="alerts-header-left">
          <AlertTriangle :size="16" :stroke-width="2.1" class="alerts-header-icon" />
          <span class="alerts-header-title">서류 제출 전 필수 체크 TOP 3 (우측 상·하단 기재 · 파일명 지정 · 블라인드 주의)</span>
        </div>
        <button
          type="button"
          class="alerts-toggle-btn"
          @click.stop="alertsCollapsed = !alertsCollapsed"
        >
          <span>{{ alertsCollapsed ? '펼치기' : '접기' }}</span>
          <ChevronDown
            :size="14"
            :stroke-width="2"
            :style="{ transform: alertsCollapsed ? 'rotate(0deg)' : 'rotate(180deg)', transition: 'transform 0.15s ease' }"
          />
        </button>
      </div>

      <div v-if="!alertsCollapsed" class="alerts-grid">
        <div
          v-for="block in criticalAlerts"
          :key="block.id"
          :class="['alert-summary-box', `tone-${block.level}`]"
        >
          <div class="alert-box-head">
            <span class="alert-box-title">{{ block.title }}</span>
            <button
              type="button"
              class="alert-filter-link"
              @click="applyAlertFilter(block.id)"
            >
              해당 대학만 보기
            </button>
          </div>
          <ul class="alert-box-list">
            <li v-for="(item, idx) in block.schools" :key="idx">
              <strong>{{ item.univ }}</strong>
              <span>{{ item.detail }}</span>
            </li>
          </ul>
        </div>
      </div>
    </section>

    <!-- 3. 검색 & 필터 컨트롤 바 -->
    <section class="docs-controls-card">
      <div class="controls-top-row">
        <div class="search-box-wrap">
          <Search :size="15" :stroke-width="2" class="search-icon" />
          <input
            v-model.trim="searchQuery"
            type="text"
            class="docs-search-input"
            placeholder="대학명, 접수처(진학/유웨이), 우측 상단, 수험번호, 우편, 백분위 등 검색..."
          />
          <button
            v-if="searchQuery"
            type="button"
            class="search-clear-btn"
            @click="searchQuery = ''"
            aria-label="검색어 지우기"
          >
            &times;
          </button>
        </div>

        <div class="controls-right-actions">
          <div class="view-mode-group">
            <button
              type="button"
              :class="['view-btn', { active: viewMode === 'cards' }]"
              @click="viewMode = 'cards'"
            >
              <LayoutGrid :size="14" :stroke-width="2" />
              <span>상세 카드</span>
            </button>
            <button
              type="button"
              :class="['view-btn', { active: viewMode === 'table' }]"
              @click="viewMode = 'table'"
            >
              <Table :size="14" :stroke-width="2" />
              <span>한눈에 비교표</span>
            </button>
          </div>

          <button
            v-if="viewMode === 'cards'"
            type="button"
            class="btn-expand-all"
            @click="toggleAllDetails"
          >
            {{ allExpanded ? '공통서류 모두 접기' : '공통서류 모두 펼치기' }}
          </button>

          <button
            v-if="activeFilter !== 'ALL' || searchQuery"
            type="button"
            class="btn-reset-filter"
            @click="resetFilters"
          >
            <RotateCcw :size="13" :stroke-width="2" />
            <span>초기화</span>
          </button>
        </div>
      </div>

      <div class="filter-chips-row">
        <button
          v-for="chip in filterChips"
          :key="chip.key"
          type="button"
          :class="['filter-chip', { active: activeFilter === chip.key, 'is-alert': chip.isAlert }]"
          @click="activeFilter = chip.key"
        >
          <span>{{ chip.label }}</span>
          <span class="chip-count">{{ chip.count }}</span>
        </button>
      </div>

      <div class="result-status-line">
        <span>표시 중: <strong>{{ filteredGuides.length }}</strong> / {{ guides.length }}개교</span>
        <span v-if="activeFilter !== 'ALL' || searchQuery" class="status-hint">
          필터가 적용되어 있습니다.
        </span>
      </div>
    </section>

    <!-- 4. 검색 결과 없음 -->
    <div v-if="filteredGuides.length === 0" class="docs-empty-state">
      <p>조건에 일치하는 대학 모집요강이 없습니다.</p>
      <button type="button" class="btn-reset-filter" @click="resetFilters">전체 29개교 보기</button>
    </div>

    <!-- 5A. 상세 카드 뷰 (반화면·모바일·데스크톱 모두 최적화) -->
    <section v-else-if="viewMode === 'cards'" class="docs-cards-list">
      <article
        v-for="item in filteredGuides"
        :key="item.id"
        :class="['doc-univ-card', { 'has-critical-marking': item.markingRule.level === 'critical' }]"
      >
        <!-- 카드 상단 헤더 -->
        <div class="univ-card-header">
          <div class="univ-title-wrap">
            <h3 class="univ-name">{{ item.univ }}</h3>
            <span class="pill-group">{{ item.group }}</span>
            <span :class="['pill-portal', portalClass(item.portal)]">{{ item.portal }}</span>
            <span v-if="item.isUpdated" class="pill-updated">해제요강 반영</span>
          </div>

          <div class="univ-badges-wrap">
            <span
              v-if="item.markingRule.level !== 'none'"
              :class="['alert-pill', item.markingRule.level === 'critical' ? 'tone-critical' : 'tone-warning']"
            >
              {{ item.markingRule.badge }}
            </span>
            <span
              v-if="item.filenameRule.level === 'strict'"
              class="alert-pill tone-warning"
            >
              {{ item.filenameRule.badge }}
            </span>
            <span
              v-if="item.docMethodCategory === 'mail' || item.docMethodCategory === 'mixed'"
              class="alert-pill tone-mail"
            >
              {{ item.docMethod }}
            </span>
            <span
              v-if="item.blindRule.level === 'anti_blind' || item.blindRule.level === 'blind_required'"
              class="alert-pill tone-slate"
            >
              {{ item.blindRule.badge }}
            </span>
          </div>
        </div>

        <!-- 3열 핵심 정보 그리드 -->
        <div class="univ-core-grid">
          <!-- ① 원서접수 기간 -->
          <div class="core-box">
            <div class="core-box-label">
              <Calendar :size="13" :stroke-width="2" />
              <span>① 원서접수 · 접수처</span>
            </div>
            <div class="core-main-value">{{ item.applyPeriod }}</div>
            <div class="core-sub-text">
              접수처: <strong>{{ item.portal }}</strong>
            </div>
            <div v-if="item.applyNote" class="core-note-text">{{ item.applyNote }}</div>
          </div>

          <!-- ② 서류제출 일정 · 대상 · 방식 -->
          <div class="core-box">
            <div class="core-box-label">
              <FileCheck2 :size="13" :stroke-width="2" />
              <span>② 서류제출 일정 · 방식</span>
            </div>
            <div class="submission-tag-row">
              <span :class="['sub-target-pill', `timing-${item.docTimingCategory}`]">
                {{ item.docTarget }}
              </span>
              <span class="sub-method-pill">{{ item.docMethod }}</span>
            </div>
            <div class="core-main-value">{{ item.docPeriod }}</div>
            <div class="core-note-text">{{ item.docDetail }}</div>
            <div class="core-originals-line">
              <span class="orig-label">최종등록 원본:</span>
              <span>{{ item.finalOriginalsDeadline }}</span>
            </div>
          </div>

          <!-- ③ 기재 · 파일명 · 블라인드 주의사항 -->
          <div class="core-box">
            <div class="core-box-label">
              <ShieldAlert :size="13" :stroke-width="2" />
              <span>③ 여백 기재 · 파일명 · 블라인드</span>
            </div>

            <div class="rule-row">
              <span :class="['rule-tag', `mark-${item.markingRule.level}`]">기재</span>
              <span :class="['rule-text', { 'is-bold-critical': item.markingRule.level === 'critical' }]">
                {{ item.markingRule.text }}
              </span>
            </div>

            <div class="rule-row">
              <span :class="['rule-tag', `fname-${item.filenameRule.level}`]">파일</span>
              <span :class="['rule-text', { 'is-bold-warn': item.filenameRule.level === 'strict' }]">
                {{ item.filenameRule.text }}
              </span>
            </div>

            <div class="rule-row">
              <span :class="['rule-tag', `blind-${item.blindRule.level}`]">유의</span>
              <span class="rule-text">{{ item.blindRule.text }}</span>
            </div>
          </div>
        </div>

        <!-- 공통 필수서류 상세 토글 -->
        <div class="univ-card-footer">
          <button
            type="button"
            class="btn-toggle-common"
            @click="toggleDetail(item.id)"
          >
            <FileText :size="13" :stroke-width="2" />
            <span>공통 필수서류 · 성적/수료확인서 상세</span>
            <ChevronDown
              :size="14"
              :stroke-width="2"
              :style="{ transform: expandedIds[item.id] ? 'rotate(180deg)' : 'rotate(0deg)', transition: 'transform 0.15s ease' }"
            />
          </button>
        </div>

        <div v-if="expandedIds[item.id]" class="common-docs-drawer">
          <div class="common-docs-grid">
            <div class="common-doc-item">
              <span class="cd-label">입학원서 출력</span>
              <span class="cd-val">{{ item.commonDocs.appForm }}</span>
            </div>
            <div class="common-doc-item">
              <span class="cd-label">수료예정확인서</span>
              <span class="cd-val">{{ item.commonDocs.completionForm }}</span>
            </div>
            <div class="common-doc-item">
              <span class="cd-label">성적증명서 기준</span>
              <span class="cd-val">{{ item.commonDocs.transcriptRule }}</span>
            </div>
            <div class="common-doc-item">
              <span class="cd-label">학업계획서·자소서</span>
              <span class="cd-val">{{ item.commonDocs.studyPlan }}</span>
            </div>
            <div class="common-doc-item">
              <span class="cd-label">공인영어 성적표</span>
              <span class="cd-val">{{ item.commonDocs.englishTest }}</span>
            </div>
          </div>
        </div>
      </article>
    </section>

    <!-- 5B. 한눈에 비교표 뷰 -->
    <section v-else class="docs-table-card">
      <div class="table-scroll-wrap">
        <table class="docs-compare-table">
          <thead>
            <tr>
              <th class="sticky-col col-univ">대학명 / 접수처</th>
              <th class="col-apply">원서접수 기간</th>
              <th class="col-submit">서류제출 대상 · 기간 · 방식</th>
              <th class="col-rules">여백 기재 · 파일명 · 블라인드 주의</th>
              <th class="col-orig">최종등록 원본</th>
              <th class="col-action">상세</th>
            </tr>
          </thead>
          <tbody>
            <template v-for="item in filteredGuides" :key="item.id">
              <tr :class="{ 'row-critical': item.markingRule.level === 'critical' }">
                <td class="sticky-col col-univ">
                  <div class="t-univ-name">{{ item.univ }}</div>
                  <div class="t-univ-meta">
                    <span :class="['pill-portal', portalClass(item.portal)]">{{ item.portal }}</span>
                    <span v-if="item.isUpdated" class="pill-updated">해제반영</span>
                  </div>
                </td>
                <td class="col-apply">
                  <div class="t-main">{{ item.applyPeriod }}</div>
                  <div class="t-sub">{{ item.applyNote }}</div>
                </td>
                <td class="col-submit">
                  <div class="t-tags">
                    <span :class="['sub-target-pill', `timing-${item.docTimingCategory}`]">{{ item.docTarget }}</span>
                    <span class="sub-method-pill">{{ item.docMethod }}</span>
                  </div>
                  <div class="t-main">{{ item.docPeriod }}</div>
                  <div class="t-sub">{{ item.docDetail }}</div>
                </td>
                <td class="col-rules">
                  <div v-if="item.markingRule.level !== 'none'" class="t-rule-line">
                    <span :class="['alert-pill', item.markingRule.level === 'critical' ? 'tone-critical' : 'tone-warning']">
                      {{ item.markingRule.badge }}
                    </span>
                    <span class="t-sub">{{ item.markingRule.text }}</span>
                  </div>
                  <div v-if="item.filenameRule.level === 'strict'" class="t-rule-line">
                    <span class="alert-pill tone-warning">{{ item.filenameRule.badge }}</span>
                    <span class="t-sub">{{ item.filenameRule.text }}</span>
                  </div>
                  <div v-if="item.blindRule.level !== 'none'" class="t-rule-line">
                    <span class="alert-pill tone-slate">{{ item.blindRule.badge }}</span>
                    <span class="t-sub">{{ item.blindRule.text }}</span>
                  </div>
                  <div
                    v-if="item.markingRule.level === 'none' && item.filenameRule.level !== 'strict' && item.blindRule.level === 'none'"
                    class="t-muted"
                  >
                    여백 기재·파일명 지정·별도 블라인드 없음 ({{ item.filenameRule.badge }})
                  </div>
                </td>
                <td class="col-orig">
                  <div class="t-sub">{{ item.finalOriginalsDeadline }}</div>
                </td>
                <td class="col-action">
                  <button
                    type="button"
                    class="btn-table-detail"
                    @click="toggleDetail(item.id)"
                  >
                    {{ expandedIds[item.id] ? '닫기' : '서류' }}
                  </button>
                </td>
              </tr>
              <tr v-if="expandedIds[item.id]" class="table-detail-row">
                <td colspan="6">
                  <div class="common-docs-grid in-table">
                    <div class="common-doc-item">
                      <span class="cd-label">입학원서 출력</span>
                      <span class="cd-val">{{ item.commonDocs.appForm }}</span>
                    </div>
                    <div class="common-doc-item">
                      <span class="cd-label">수료예정확인서</span>
                      <span class="cd-val">{{ item.commonDocs.completionForm }}</span>
                    </div>
                    <div class="common-doc-item">
                      <span class="cd-label">성적증명서 기준</span>
                      <span class="cd-val">{{ item.commonDocs.transcriptRule }}</span>
                    </div>
                    <div class="common-doc-item">
                      <span class="cd-label">학업계획서·자소서</span>
                      <span class="cd-val">{{ item.commonDocs.studyPlan }}</span>
                    </div>
                    <div class="common-doc-item">
                      <span class="cd-label">공인영어 성적표</span>
                      <span class="cd-val">{{ item.commonDocs.englishTest }}</span>
                    </div>
                  </div>
                </td>
              </tr>
            </template>
          </tbody>
        </table>
      </div>
    </section>
  </div>
</template>

<script>
import {
  AlertTriangle,
  Calendar,
  ChevronDown,
  FileCheck2,
  FileText,
  LayoutGrid,
  RotateCcw,
  Search,
  ShieldAlert,
  Table
} from 'lucide-vue-next';
import {
  CRITICAL_ALERTS_SUMMARY,
  RECRUIT_GUIDES_2027,
  RECRUIT_GUIDE_META
} from '../data/recruitGuides2027';

export default {
  name: 'ApplicationDocsGuide',
  components: {
    AlertTriangle,
    Calendar,
    ChevronDown,
    FileCheck2,
    FileText,
    LayoutGrid,
    RotateCcw,
    Search,
    ShieldAlert,
    Table
  },
  data() {
    return {
      meta: RECRUIT_GUIDE_META,
      criticalAlerts: CRITICAL_ALERTS_SUMMARY,
      guides: RECRUIT_GUIDES_2027,
      alertsCollapsed: false,
      searchQuery: '',
      activeFilter: 'ALL',
      viewMode: 'cards', // 'cards' | 'table'
      expandedIds: {}
    };
  },
  computed: {
    filterChips() {
      const g = this.guides;
      return [
        { key: 'ALL', label: '전체', count: g.length, isAlert: false },
        {
          key: 'MARKING',
          label: '★ 여백·상하단 기재',
          count: g.filter(x => x.markingRule.level !== 'none').length,
          isAlert: true
        },
        {
          key: 'FILENAME',
          label: '파일명 지정',
          count: g.filter(x => x.filenameRule.level === 'strict').length,
          isAlert: true
        },
        {
          key: 'BLIND',
          label: '블라인드·가림 주의',
          count: g.filter(x => x.blindRule.level !== 'none').length,
          isAlert: false
        },
        {
          key: 'DOC_ALL',
          label: '지원자 전원 제출',
          count: g.filter(x => x.docTimingCategory === 'all').length,
          isAlert: false
        },
        {
          key: 'DOC_STAGE1',
          label: '1단계·대상자만',
          count: g.filter(x => x.docTimingCategory === 'stage1').length,
          isAlert: false
        },
        {
          key: 'MAIL',
          label: '등기우편·방문 포함',
          count: g.filter(x => x.docMethodCategory === 'mail' || x.docMethodCategory === 'mixed').length,
          isAlert: false
        },
        {
          key: 'JINHAK',
          label: '진학어플라이',
          count: g.filter(x => x.portal.includes('진학')).length,
          isAlert: false
        },
        {
          key: 'UWAY',
          label: '유웨이어플라이',
          count: g.filter(x => x.portal.includes('유웨이')).length,
          isAlert: false
        }
      ];
    },
    filteredGuides() {
      let list = this.guides;

      if (this.activeFilter === 'MARKING') {
        list = list.filter(x => x.markingRule.level !== 'none');
      } else if (this.activeFilter === 'FILENAME') {
        list = list.filter(x => x.filenameRule.level === 'strict');
      } else if (this.activeFilter === 'BLIND') {
        list = list.filter(x => x.blindRule.level !== 'none');
      } else if (this.activeFilter === 'DOC_ALL') {
        list = list.filter(x => x.docTimingCategory === 'all');
      } else if (this.activeFilter === 'DOC_STAGE1') {
        list = list.filter(x => x.docTimingCategory === 'stage1');
      } else if (this.activeFilter === 'MAIL') {
        list = list.filter(x => x.docMethodCategory === 'mail' || x.docMethodCategory === 'mixed');
      } else if (this.activeFilter === 'JINHAK') {
        list = list.filter(x => x.portal.includes('진학'));
      } else if (this.activeFilter === 'UWAY') {
        list = list.filter(x => x.portal.includes('유웨이'));
      }

      const q = (this.searchQuery || '').trim().toLowerCase();
      if (!q) return list;

      return list.filter(x => {
        const hay = [
          x.univ,
          x.group,
          x.portal,
          x.applyPeriod,
          x.applyNote,
          x.docTarget,
          x.docPeriod,
          x.docMethod,
          x.docDetail,
          x.finalOriginalsDeadline,
          x.markingRule.badge,
          x.markingRule.text,
          x.filenameRule.badge,
          x.filenameRule.text,
          x.blindRule.badge,
          x.blindRule.text,
          x.commonDocs.appForm,
          x.commonDocs.completionForm,
          x.commonDocs.transcriptRule,
          x.commonDocs.studyPlan,
          x.commonDocs.englishTest
        ]
          .join(' ')
          .toLowerCase();
        return hay.includes(q);
      });
    },
    allExpanded() {
      if (!this.filteredGuides.length) return false;
      return this.filteredGuides.every(x => !!this.expandedIds[x.id]);
    }
  },
  methods: {
    portalClass(portal) {
      if (portal.includes('진학')) return 'is-jinhak';
      if (portal.includes('유웨이')) return 'is-uway';
      return 'is-agency';
    },
    applyAlertFilter(blockId) {
      if (blockId === 'marking') this.activeFilter = 'MARKING';
      else if (blockId === 'filename') this.activeFilter = 'FILENAME';
      else if (blockId === 'blind') this.activeFilter = 'BLIND';
      this.searchQuery = '';
    },
    resetFilters() {
      this.activeFilter = 'ALL';
      this.searchQuery = '';
    },
    toggleDetail(id) {
      this.expandedIds = {
        ...this.expandedIds,
        [id]: !this.expandedIds[id]
      };
    },
    toggleAllDetails() {
      const nextState = !this.allExpanded;
      const updated = { ...this.expandedIds };
      for (const item of this.filteredGuides) {
        updated[item.id] = nextState;
      }
      this.expandedIds = updated;
    }
  }
};
</script>

<style scoped src="../styles/ApplicationDocsGuide.css"></style>
