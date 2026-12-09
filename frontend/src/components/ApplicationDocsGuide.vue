<template>
  <div class="docs-guide-container">
    <!-- 1. 상단 헤더 카드 -->
    <section class="docs-header-card">
      <div class="docs-header-main">
        <div class="docs-title-row">
          <div class="docs-title-left">
            <h2 class="docs-title">2027학년도 대학별 원서접수 · 학점은행제 · 공인영어 가이드</h2>
            <span class="docs-count-badge">31개교 일반·학사 요강 검증</span>
          </div>
          <div class="docs-clock-pill" title="현재 접속한 컴퓨터의 날짜·시간을 기준으로 마감일이 빠른 순으로 정렬됩니다">
            <Clock :size="13" :stroke-width="2.1" />
            <span>컴퓨터 기준: <strong>{{ formattedNow }}</strong></span>
          </div>
        </div>
        <p class="docs-subtitle">
          일반·학사편입 기준으로 다가오는 일정순 정렬 · 학점은행제(일반/학사) 제출서류 및 공인영어 반영 대학을 한눈에 확인합니다.
        </p>
        <p class="docs-excluded-note">{{ meta.excludedNote }}</p>
      </div>
    </section>

    <!-- 2. 필수 체크 TOP 3 배너 (접기/펼치기) -->
    <section class="alerts-banner-card">
      <div class="alerts-banner-header" @click="alertsCollapsed = !alertsCollapsed">
        <div class="alerts-header-left">
          <AlertTriangle :size="16" :stroke-width="2.1" class="alerts-header-icon" />
          <span class="alerts-header-title">서류 제출 · 학점은행제 필수 체크 TOP 3 (여백 기재 · 파일명 지정 · 학은제 주의)</span>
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
              {{ block.id === 'credit_bank_tips' ? '주의 대학 보기' : '해당 대학만 보기' }}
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

    <!-- 3. 검색 & 정렬 & 필터 컨트롤 바 -->
    <section class="docs-controls-card">
      <div class="controls-top-row">
        <div class="search-box-wrap">
          <Search :size="15" :stroke-width="2" class="search-icon" />
          <input
            v-model.trim="searchQuery"
            type="text"
            class="docs-search-input"
            placeholder="대학명, 입학원서, 학점은행제(서약서·80학점·성적증명서만·불가), 공인영어, 우측 상단, 파일명 검색..."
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
              :class="['view-btn', { active: viewMode === 'table' }]"
              @click="viewMode = 'table'"
            >
              <Table :size="14" :stroke-width="2" />
              <span>한눈에 비교표</span>
            </button>
            <button
              type="button"
              :class="['view-btn', { active: viewMode === 'cards' }]"
              @click="viewMode = 'cards'"
            >
              <LayoutGrid :size="14" :stroke-width="2" />
              <span>상세 카드</span>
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
            v-if="activeFilter !== 'ALL' || searchQuery || sortMode !== 'doc'"
            type="button"
            class="btn-reset-filter"
            @click="resetFilters"
          >
            <RotateCcw :size="13" :stroke-width="2" />
            <span>초기화</span>
          </button>
        </div>
      </div>

      <!-- 정렬 기준 바 -->
      <div class="sort-bar-row">
        <div class="sort-label-wrap">
          <ArrowUpDown :size="13" :stroke-width="2" />
          <span>정렬 순서</span>
        </div>
        <div class="sort-pills-group">
          <button
            v-for="opt in sortOptions"
            :key="opt.key"
            type="button"
            :class="['sort-pill', { active: sortMode === opt.key }]"
            @click="sortMode = opt.key"
          >
            {{ opt.label }}
          </button>
        </div>
      </div>

      <div class="filter-chips-row">
        <button
          v-for="chip in filterChips"
          :key="chip.key"
          type="button"
          :class="['filter-chip', { active: activeFilter === chip.key, 'is-alert': chip.isAlert, 'is-focus': chip.isFocus }]"
          @click="activeFilter = chip.key"
        >
          <span>{{ chip.label }}</span>
          <span class="chip-count">{{ chip.count }}</span>
        </button>
      </div>

      <div class="result-status-line">
        <span>
          표시 중: <strong>{{ sortedAndFilteredGuides.length }}</strong> / {{ guides.length }}개교
          <span class="status-sort-note">· {{ currentSortDescription }}</span>
        </span>
        <span v-if="activeFilter !== 'ALL' || searchQuery" class="status-hint">
          필터가 적용되어 있습니다.
        </span>
      </div>
    </section>

    <!-- 4. 검색 결과 없음 -->
    <div v-if="sortedAndFilteredGuides.length === 0" class="docs-empty-state">
      <p>조건에 일치하는 대학 모집요강이 없습니다.</p>
      <button type="button" class="btn-reset-filter" @click="resetFilters">전체 31개교 보기</button>
    </div>

    <!-- 5A. 상세 카드 뷰 (반화면·모바일·데스크톱 모두 최적화) -->
    <section v-else-if="viewMode === 'cards'" class="docs-cards-list">
      <article
        v-for="row in sortedAndFilteredGuides"
        :key="row.item.id"
        :class="[
          'doc-univ-card',
          {
            'has-critical-marking': row.item.markingRule.level === 'critical',
            'is-all-ended': sortMode !== 'tier' && row.primary.state === 'ended'
          }
        ]"
      >
        <!-- 카드 상단 헤더 -->
        <div class="univ-card-header">
          <div class="univ-title-wrap">
            <h3 class="univ-name">{{ row.item.univ }}</h3>
            <span class="pill-group">{{ row.item.group }}</span>
            <span :class="['pill-portal', row.portalCls]">{{ row.item.portal }}</span>
            <span v-if="row.item.isUpdated" class="pill-updated">해제요강 반영</span>
            <span :class="['timeline-status-pill', row.primary.toneClass]">
              {{ row.primary.badgeText }}
            </span>
          </div>

          <div class="univ-badges-wrap">
            <span
              v-if="row.item.submissionChecklist && row.item.submissionChecklist.appFormStatus !== 'none'"
              :class="[
                'alert-pill',
                row.item.submissionChecklist.appFormStatus === 'required' ? 'tone-app-req' : 'tone-app-final'
              ]"
            >
              {{ row.item.submissionChecklist.appFormBadge }}
            </span>
            <span
              v-if="row.item.englishTrack.status === 'required_all' || row.item.englishTrack.status === 'required_partial'"
              :class="['alert-pill', row.item.englishTrack.status === 'required_all' ? 'tone-english-all' : 'tone-english-part']"
            >
              {{ row.item.englishTrack.badge }}
            </span>
            <span
              v-if="row.item.markingRule.level !== 'none'"
              :class="['alert-pill', row.item.markingRule.level === 'critical' ? 'tone-critical' : 'tone-warning']"
            >
              {{ row.item.markingRule.badge }}
            </span>
            <span
              v-if="row.item.filenameRule.level === 'strict'"
              class="alert-pill tone-warning"
            >
              {{ row.item.filenameRule.badge }}
            </span>
            <span
              v-if="row.item.docMethodCategory === 'mail' || row.item.docMethodCategory === 'mixed'"
              class="alert-pill tone-mail"
            >
              {{ row.item.docMethod }}
            </span>
            <span
              v-if="row.item.blindRule.level === 'anti_blind' || row.item.blindRule.level === 'blind_required'"
              class="alert-pill tone-slate"
            >
              {{ row.item.blindRule.badge }}
            </span>
          </div>
        </div>

        <!-- 3열 핵심 정보 그리드 -->
        <div :class="['univ-core-grid', { 'is-doc-first': sortMode === 'doc' }]">
          <!-- 원서접수 기간 -->
          <div :class="['core-box', 'core-box-apply', { 'is-ended-box': row.applyState.state === 'ended' }]">
            <div class="core-box-label-row">
              <div class="core-box-label">
                <Calendar :size="13" :stroke-width="2" />
                <span>{{ sortMode === 'doc' ? '② 원서접수 · 접수처' : '① 원서접수 · 접수처' }}</span>
              </div>
              <span :class="['box-state-tag', row.applyState.toneClass]">
                {{ row.applyState.shortText }}
              </span>
            </div>
            <div class="schedule-lines-stack">
              <div
                v-for="(line, lIdx) in row.applyLines"
                :key="lIdx"
                class="schedule-line-item"
              >
                <span v-if="line.label" class="schedule-line-label">{{ line.label }}</span>
                <span class="core-main-value">{{ line.dateText }}</span>
                <span v-if="line.note" class="schedule-line-note">({{ line.note }})</span>
              </div>
            </div>
            <div class="core-sub-text">
              접수처: <strong>{{ row.item.portal }}</strong>
            </div>
            <div v-if="row.item.applyNote" class="core-note-text">{{ row.item.applyNote }}</div>
          </div>

          <!-- 서류제출 일정 · 대상 · 방식 -->
          <div :class="['core-box', 'core-box-doc', { 'is-ended-box': row.docState.state === 'ended' }]">
            <div class="core-box-label-row">
              <div class="core-box-label">
                <FileCheck2 :size="13" :stroke-width="2" />
                <span>{{ sortMode === 'doc' ? '① 서류제출 일정 · 방식' : '② 서류제출 일정 · 방식' }}</span>
              </div>
              <span :class="['box-state-tag', row.docState.toneClass]">
                {{ row.docState.shortText }}
              </span>
            </div>
            <div class="submission-tag-row">
              <span :class="['sub-target-pill', `timing-${row.item.docTimingCategory}`]">
                {{ row.item.docTarget }}
              </span>
              <span class="sub-method-pill">{{ row.item.docMethod }}</span>
            </div>
            <div class="schedule-lines-stack">
              <div
                v-for="(line, lIdx) in row.docLines"
                :key="lIdx"
                class="schedule-line-item"
              >
                <span v-if="line.label" class="schedule-line-label">{{ line.label }}</span>
                <span class="core-main-value">{{ line.dateText }}</span>
                <span v-if="line.note" class="schedule-line-note">({{ line.note }})</span>
              </div>
            </div>
            <div class="core-note-text">{{ row.item.docDetail }}</div>
            <div class="core-originals-line">
              <span class="orig-label">최종등록 원본:</span>
              <span>{{ row.item.finalOriginalsDeadline }}</span>
            </div>
          </div>

          <!-- 기재 · 파일명 · 블라인드 주의사항 -->
          <div class="core-box core-box-rules">
            <div class="core-box-label">
              <ShieldAlert :size="13" :stroke-width="2" />
              <span>③ 여백 기재 · 파일명 · 블라인드</span>
            </div>

            <div class="rule-row">
              <span :class="['rule-tag', `mark-${row.item.markingRule.level}`]">기재</span>
              <span :class="['rule-text', { 'is-bold-critical': row.item.markingRule.level === 'critical' }]">
                {{ row.item.markingRule.text }}
              </span>
            </div>

            <div class="rule-row">
              <span :class="['rule-tag', `fname-${row.item.filenameRule.level}`]">파일</span>
              <span :class="['rule-text', { 'is-bold-warn': row.item.filenameRule.level === 'strict' }]">
                {{ row.item.filenameRule.text }}
              </span>
            </div>

            <div class="rule-row">
              <span :class="['rule-tag', `blind-${row.item.blindRule.level}`]">유의</span>
              <span class="rule-text">{{ row.item.blindRule.text }}</span>
            </div>
          </div>
        </div>

        <!-- 필수 제출서류 + 학점은행제(일반 · 학사) & 공인영어 상시 노출 스트립 -->
        <div class="credit-bank-strip">
          <div v-if="row.item.submissionChecklist" class="req-checklist-box">
            <div class="req-checklist-head">
              <span class="req-checklist-title">
                <FileCheck2 :size="13" :stroke-width="2" />
                <span>필수 제출서류 (공통)</span>
              </span>
              <span :class="['req-app-pill', `is-${row.item.submissionChecklist.appFormStatus}`]">
                {{ row.item.submissionChecklist.appFormBadge }}
              </span>
            </div>
            <ul class="req-items-list">
              <li
                v-for="(docItem, dIdx) in row.item.submissionChecklist.items"
                :key="dIdx"
                :class="[
                  'req-item-row',
                  { 'is-appform-item': dIdx === 0 && row.item.submissionChecklist.appFormStatus === 'required' }
                ]"
              >
                <span class="req-item-num">{{ splitChecklistItem(docItem).num }}</span>
                <span class="req-item-body">{{ splitChecklistItem(docItem).body }}</span>
              </li>
            </ul>
          </div>

          <div class="cb-strip-head">
            <div class="cb-strip-title-wrap">
              <GraduationCap :size="14" :stroke-width="2" class="cb-icon" />
              <span class="cb-strip-title">학점은행제 제출서류 (일반 · 학사)</span>
              <span
                :class="[
                  'cb-summary-pill',
                  {
                    'is-strict': row.item.creditBankDocs.tags.includes('degree_only_general'),
                    'is-alt': row.item.creditBankDocs.tags.includes('pledge_or_alt') || row.item.creditBankDocs.tags.includes('extra_deadline')
                  }
                ]"
              >
                {{ row.item.creditBankDocs.badge }}
              </span>
            </div>
            <div
              v-if="row.item.englishTrack.status !== 'none'"
              :class="[
                'cb-english-pill',
                row.item.englishTrack.status === 'required_all'
                  ? 'is-eng-all'
                  : row.item.englishTrack.status === 'required_partial'
                  ? 'is-eng-part'
                  : 'is-eng-opt'
              ]"
            >
              <Globe :size="12" :stroke-width="2" />
              <span>{{ row.item.englishTrack.badge }}</span>
            </div>
          </div>

          <div class="cb-grid">
            <div class="cb-col">
              <span class="cb-track-tag is-gen">일반편입 (전문학사 · 학사과정)</span>
              <p class="cb-track-text">{{ row.item.creditBankDocs.general }}</p>
            </div>
            <div class="cb-col">
              <span class="cb-track-tag is-bac">학사편입 (학사학위)</span>
              <p class="cb-track-text">{{ row.item.creditBankDocs.bachelor }}</p>
            </div>
          </div>

          <div v-if="row.item.englishTrack.status !== 'none'" class="cb-english-line">
            <span class="cb-eng-label">공인영어 반영</span>
            <span class="cb-eng-text">{{ row.item.englishTrack.scope }} · <strong>제출:</strong> {{ row.item.englishTrack.deadline }}</span>
          </div>
        </div>

        <!-- 공통 필수서류 상세 토글 -->
        <div class="univ-card-footer">
          <button
            type="button"
            class="btn-toggle-common"
            @click="toggleDetail(row.item.id)"
          >
            <FileText :size="13" :stroke-width="2" />
            <span>정규대 공통서류 · 성적/수료확인서 상세</span>
            <ChevronDown
              :size="14"
              :stroke-width="2"
              :style="{ transform: expandedIds[row.item.id] ? 'rotate(180deg)' : 'rotate(0deg)', transition: 'transform 0.15s ease' }"
            />
          </button>
        </div>

        <div v-if="expandedIds[row.item.id]" class="common-docs-drawer">
          <div class="common-docs-grid">
            <div class="common-doc-item">
              <span class="cd-label">입학원서 출력</span>
              <span class="cd-val">{{ row.item.commonDocs.appForm }}</span>
            </div>
            <div class="common-doc-item">
              <span class="cd-label">수료예정확인서</span>
              <span class="cd-val">{{ row.item.commonDocs.completionForm }}</span>
            </div>
            <div class="common-doc-item">
              <span class="cd-label">성적증명서 기준</span>
              <span class="cd-val">{{ row.item.commonDocs.transcriptRule }}</span>
            </div>
            <div class="common-doc-item">
              <span class="cd-label">학업계획서·자소서</span>
              <span class="cd-val">{{ row.item.commonDocs.studyPlan }}</span>
            </div>
            <div class="common-doc-item">
              <span class="cd-label">공인영어 세부</span>
              <span class="cd-val">{{ row.item.commonDocs.englishTest }}</span>
            </div>
          </div>
        </div>
      </article>
    </section>

    <!-- 5B. 한눈에 비교표 뷰 (같은 날짜별 색상 그룹 분리 뷰) -->
    <section v-else class="docs-table-groups-outer">
      <div class="table-scroll-wrap">
        <div class="table-groups-container">
          <!-- 공통 컬럼 헤더 -->
          <div class="docs-table-head-card">
            <table class="docs-compare-table">
              <colgroup>
                <col style="width: 185px;" />
                <template v-if="sortMode === 'doc'">
                  <col style="width: 235px;" />
                  <col style="width: 190px;" />
                </template>
                <template v-else>
                  <col style="width: 190px;" />
                  <col style="width: 235px;" />
                </template>
                <col style="width: 365px;" />
                <col style="width: 175px;" />
                <col style="width: 58px;" />
              </colgroup>
              <thead>
                <tr>
                  <th class="sticky-col col-univ">대학명 / 다가오는 일정</th>
                  <template v-if="sortMode === 'doc'">
                    <th class="col-submit is-primary-sort-th">서류제출 대상 · 기간 · 방식</th>
                    <th class="col-apply">원서접수 기간</th>
                  </template>
                  <template v-else>
                    <th :class="['col-apply', { 'is-primary-sort-th': sortMode === 'apply' }]">원서접수 기간</th>
                    <th class="col-submit">서류제출 대상 · 기간 · 방식</th>
                  </template>
                  <th class="col-cb">필수 제출서류 · 학은제(일반/학사) · 공인영어</th>
                  <th class="col-rules">최종원본 · 기재/블라인드</th>
                  <th class="col-action">상세</th>
                </tr>
              </thead>
            </table>
          </div>

          <!-- 날짜별 색상 그룹 카드 (칸 사이 간격 분리) -->
          <div
            v-for="group in groupedGuideSections"
            :key="group.key"
            :class="['docs-group-card', group.themeClass]"
          >
            <div v-if="group.showHeader" class="docs-group-banner">
              <div class="dgb-left">
                <span class="dgb-date-pill">{{ group.dateLabel }}</span>
                <span class="dgb-rel-pill">{{ group.relLabel }}</span>
                <span class="dgb-count">{{ group.rows.length }}개교</span>
              </div>
              <div class="dgb-univs">{{ group.univSummary }}</div>
            </div>

            <table class="docs-compare-table">
              <colgroup>
                <col style="width: 185px;" />
                <template v-if="sortMode === 'doc'">
                  <col style="width: 235px;" />
                  <col style="width: 190px;" />
                </template>
                <template v-else>
                  <col style="width: 190px;" />
                  <col style="width: 235px;" />
                </template>
                <col style="width: 365px;" />
                <col style="width: 175px;" />
                <col style="width: 58px;" />
              </colgroup>
              <tbody>
                <template v-for="row in group.rows" :key="row.item.id">
                  <tr
                    :class="{
                      'row-critical': row.item.markingRule.level === 'critical',
                      'row-ended': sortMode !== 'tier' && row.primary.state === 'ended'
                    }"
                  >
                    <td class="sticky-col col-univ">
                      <div class="t-univ-top">
                        <span class="t-univ-name">{{ row.item.univ }}</span>
                        <span :class="['pill-portal', row.portalCls]">{{ row.shortPortal }}</span>
                        <span v-if="row.item.isUpdated" class="pill-updated">해제</span>
                      </div>
                      <div class="t-timeline-wrap">
                        <span :class="['timeline-status-pill is-compact', row.primary.toneClass]">
                          {{ row.primary.compactBadgeText || row.primary.badgeText }}
                        </span>
                      </div>
                    </td>

                    <!-- 서류제출순일 때: 서류제출 열을 먼저 배치 -->
                    <template v-if="sortMode === 'doc'">
                      <td :class="['col-submit', { 'is-ended-cell': row.docState.state === 'ended' }]" :title="row.item.docDetail">
                        <div class="t-tags">
                          <span :class="['box-state-tag', row.docState.toneClass]">
                            {{ row.docState.shortText }}
                          </span>
                          <span :class="['sub-target-pill', `timing-${row.item.docTimingCategory}`]">{{ row.item.docTarget }}</span>
                          <span class="sub-method-pill">{{ row.item.docMethod }}</span>
                        </div>
                        <div class="t-date-stack">
                          <div v-for="(line, lIdx) in row.docLines" :key="lIdx" class="t-date-row">
                            <span v-if="line.label" class="t-date-tag">{{ line.label }}</span>
                            <span class="t-date-main">{{ line.dateText }}</span>
                            <span v-if="line.note" class="t-date-note">({{ line.note }})</span>
                          </div>
                        </div>
                      </td>
                      <td :class="['col-apply', { 'is-ended-cell': row.applyState.state === 'ended' }]" :title="row.item.applyNote || row.item.applyPeriod">
                        <div class="t-cell-state">
                          <span :class="['box-state-tag', row.applyState.toneClass]">
                            {{ row.applyState.shortText }}
                          </span>
                        </div>
                        <div class="t-date-stack">
                          <div v-for="(line, lIdx) in row.applyLines" :key="lIdx" class="t-date-row">
                            <span v-if="line.label" class="t-date-tag">{{ line.label }}</span>
                            <span class="t-date-main">{{ line.dateText }}</span>
                            <span v-if="line.note" class="t-date-note">({{ line.note }})</span>
                          </div>
                        </div>
                      </td>
                    </template>

                    <!-- 기본 / 원서접수순 / 대학라인순: 원서접수 열이 먼저 -->
                    <template v-else>
                      <td :class="['col-apply', { 'is-ended-cell': row.applyState.state === 'ended' }]" :title="row.item.applyNote || row.item.applyPeriod">
                        <div class="t-cell-state">
                          <span :class="['box-state-tag', row.applyState.toneClass]">
                            {{ row.applyState.shortText }}
                          </span>
                        </div>
                        <div class="t-date-stack">
                          <div v-for="(line, lIdx) in row.applyLines" :key="lIdx" class="t-date-row">
                            <span v-if="line.label" class="t-date-tag">{{ line.label }}</span>
                            <span class="t-date-main">{{ line.dateText }}</span>
                            <span v-if="line.note" class="t-date-note">({{ line.note }})</span>
                          </div>
                        </div>
                      </td>
                      <td :class="['col-submit', { 'is-ended-cell': row.docState.state === 'ended' }]" :title="row.item.docDetail">
                        <div class="t-tags">
                          <span :class="['box-state-tag', row.docState.toneClass]">
                            {{ row.docState.shortText }}
                          </span>
                          <span :class="['sub-target-pill', `timing-${row.item.docTimingCategory}`]">{{ row.item.docTarget }}</span>
                          <span class="sub-method-pill">{{ row.item.docMethod }}</span>
                        </div>
                        <div class="t-date-stack">
                          <div v-for="(line, lIdx) in row.docLines" :key="lIdx" class="t-date-row">
                            <span v-if="line.label" class="t-date-tag">{{ line.label }}</span>
                            <span class="t-date-main">{{ line.dateText }}</span>
                            <span v-if="line.note" class="t-date-note">({{ line.note }})</span>
                          </div>
                        </div>
                      </td>
                    </template>

                    <!-- 필수 제출서류 · 학점은행제 (일반 · 학사) / 공인영어 열 -->
                    <td class="col-cb">
                      <div class="t-cb-badges">
                        <span
                          v-if="row.item.submissionChecklist"
                          :class="['req-app-pill is-compact', `is-${row.item.submissionChecklist.appFormStatus}`]"
                        >
                          {{ row.item.submissionChecklist.appFormBadge }}
                        </span>
                        <span
                          :class="[
                            'cb-summary-pill is-compact',
                            {
                              'is-strict': row.item.creditBankDocs.tags.includes('degree_only_general'),
                              'is-alt': row.item.creditBankDocs.tags.includes('pledge_or_alt') || row.item.creditBankDocs.tags.includes('extra_deadline')
                            }
                          ]"
                        >
                          {{ row.item.creditBankDocs.badge }}
                        </span>
                        <span
                          v-if="row.item.englishTrack.status !== 'none'"
                          :class="[
                            'cb-english-pill is-compact',
                            row.item.englishTrack.status === 'required_all'
                              ? 'is-eng-all'
                              : row.item.englishTrack.status === 'required_partial'
                              ? 'is-eng-part'
                              : 'is-eng-opt'
                          ]"
                        >
                          {{ row.item.englishTrack.badge }}
                        </span>
                      </div>
                      <div v-if="row.item.submissionChecklist" class="t-req-checklist">
                        <div class="t-req-head">
                          <span class="t-cb-tag is-req">제출</span>
                          <span class="t-req-title">필수 제출서류</span>
                        </div>
                        <ul class="t-req-list">
                          <li
                            v-for="(docItem, dIdx) in row.item.submissionChecklist.items"
                            :key="dIdx"
                            :class="[
                              't-req-item',
                              { 'is-appform': dIdx === 0 && row.item.submissionChecklist.appFormStatus === 'required' }
                            ]"
                          >
                            <span class="t-req-num">{{ splitChecklistItem(docItem).num }}</span>
                            <span class="t-req-body">{{ splitChecklistItem(docItem).body }}</span>
                          </li>
                        </ul>
                      </div>
                      <div class="t-cb-lines">
                        <div class="t-cb-row">
                          <span class="t-cb-tag is-gen">일반</span>
                          <span class="t-cb-val">{{ row.item.creditBankDocs.general }}</span>
                        </div>
                        <div class="t-cb-row">
                          <span class="t-cb-tag is-bac">학사</span>
                          <span class="t-cb-val">{{ row.item.creditBankDocs.bachelor }}</span>
                        </div>
                        <div v-if="row.item.englishTrack.status === 'required_all' || row.item.englishTrack.status === 'required_partial'" class="t-cb-row">
                          <span class="t-cb-tag is-eng">영어</span>
                          <span class="t-cb-val">{{ row.item.englishTrack.scope }}</span>
                        </div>
                      </div>
                    </td>

                    <!-- 최종등록 원본 + 기재/파일/블라인드 -->
                    <td class="col-rules" :title="row.item.finalOriginalsDeadline">
                      <div class="t-orig-compact">
                        <span class="t-orig-label">최종원본:</span>
                        <span v-for="(line, lIdx) in row.finalLines" :key="lIdx" class="t-orig-val">
                          <template v-if="line.label">{{ line.label }} </template>{{ line.dateText }}
                        </span>
                      </div>
                      <div class="t-rule-pills">
                        <span
                          v-if="row.item.markingRule.level !== 'none'"
                          :class="['alert-pill', row.item.markingRule.level === 'critical' ? 'tone-critical' : 'tone-warning']"
                          :title="row.item.markingRule.text"
                        >
                          {{ row.item.markingRule.badge }}
                        </span>
                        <span
                          v-if="row.item.filenameRule.level === 'strict'"
                          class="alert-pill tone-warning"
                          :title="row.item.filenameRule.text"
                        >
                          {{ row.item.filenameRule.badge }}
                        </span>
                        <span
                          v-if="row.item.blindRule.level !== 'none'"
                          class="alert-pill tone-slate"
                          :title="row.item.blindRule.text"
                        >
                          {{ row.item.blindRule.badge }}
                        </span>
                      </div>
                    </td>

                    <td class="col-action">
                      <button
                        type="button"
                        class="btn-table-detail"
                        @click="toggleDetail(row.item.id)"
                      >
                        {{ expandedIds[row.item.id] ? '닫기' : '상세' }}
                      </button>
                    </td>
                  </tr>
                  <tr v-if="expandedIds[row.item.id]" class="table-detail-row">
                    <td colspan="6">
                      <div class="table-detail-panel">
                        <div class="table-detail-notes">
                          <div v-if="row.item.applyNote" class="tdn-item">
                            <span class="cd-label">원서접수 참고</span>
                            <span class="cd-val">{{ row.item.applyNote }}</span>
                          </div>
                          <div class="tdn-item">
                            <span class="cd-label">서류제출 방법</span>
                            <span class="cd-val">{{ row.item.docDetail }}</span>
                          </div>
                          <div v-if="row.item.englishTrack.status !== 'none'" class="tdn-item">
                            <span class="cd-label">공인영어 반영·기한</span>
                            <span class="cd-val">{{ row.item.englishTrack.scope }} ({{ row.item.englishTrack.deadline }})</span>
                          </div>
                          <div v-if="row.item.markingRule.level !== 'none'" class="tdn-item">
                            <span class="cd-label">여백 기재</span>
                            <span class="cd-val">{{ row.item.markingRule.text }}</span>
                          </div>
                          <div class="tdn-item">
                            <span class="cd-label">파일 규격</span>
                            <span class="cd-val">{{ row.item.filenameRule.text }}</span>
                          </div>
                          <div v-if="row.item.blindRule.level !== 'none'" class="tdn-item">
                            <span class="cd-label">블라인드 · 유의</span>
                            <span class="cd-val">{{ row.item.blindRule.text }}</span>
                          </div>
                        </div>
                        <div class="common-docs-grid in-table">
                          <div class="common-doc-item">
                            <span class="cd-label">입학원서 출력</span>
                            <span class="cd-val">{{ row.item.commonDocs.appForm }}</span>
                          </div>
                          <div class="common-doc-item">
                            <span class="cd-label">수료예정확인서</span>
                            <span class="cd-val">{{ row.item.commonDocs.completionForm }}</span>
                          </div>
                          <div class="common-doc-item">
                            <span class="cd-label">성적증명서 기준</span>
                            <span class="cd-val">{{ row.item.commonDocs.transcriptRule }}</span>
                          </div>
                          <div class="common-doc-item">
                            <span class="cd-label">학업계획서·자소서</span>
                            <span class="cd-val">{{ row.item.commonDocs.studyPlan }}</span>
                          </div>
                          <div class="common-doc-item">
                            <span class="cd-label">공인영어 세부</span>
                            <span class="cd-val">{{ row.item.commonDocs.englishTest }}</span>
                          </div>
                        </div>
                      </div>
                    </td>
                  </tr>
                </template>
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </section>
  </div>
</template>

<script>
import {
  AlertTriangle,
  ArrowUpDown,
  Calendar,
  ChevronDown,
  Clock,
  FileCheck2,
  FileText,
  Globe,
  GraduationCap,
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

const WEEKDAYS_KO = ['일', '월', '화', '수', '목', '금', '토'];
const EVENT_TYPE_PRIORITY = { apply: 0, doc: 1, final: 2 };
const KST_OFFSET_MS = 9 * 3600000;

function toKstDate(ms) {
  return new Date(ms + KST_OFFSET_MS);
}

function calendarDaysDiff(nowMs, targetMs) {
  const a = toKstDate(nowMs);
  const b = toKstDate(targetMs);
  const dayA = Date.UTC(a.getUTCFullYear(), a.getUTCMonth(), a.getUTCDate());
  const dayB = Date.UTC(b.getUTCFullYear(), b.getUTCMonth(), b.getUTCDate());
  return Math.round((dayB - dayA) / 86400000);
}

function formatShortDateTime(ms) {
  const d = toKstDate(ms);
  const month = d.getUTCMonth() + 1;
  const date = d.getUTCDate();
  const hh = String(d.getUTCHours()).padStart(2, '0');
  const mm = String(d.getUTCMinutes()).padStart(2, '0');
  if (hh === '23' && mm === '59') {
    return `${month}. ${date}.`;
  }
  return `${month}. ${date}. ${hh}:${mm}`;
}

function formatShortDate(ms) {
  const d = toKstDate(ms);
  return `${d.getUTCMonth() + 1}. ${d.getUTCDate()}.`;
}

function compactKoreanDate(str) {
  return String(str || '')
    .replace(/\b2026\.\s*/g, '')
    .replace(/\b2027\.\s*/g, '')
    .replace(/(\d{1,2})\.\s*(\d{1,2})\.(?=\s*\()/g, '$1.$2')
    .replace(/(\d{1,2})\.\s+(\d{1,2})\./g, '$1.$2')
    .replace(/(\d{1,2})\.\s*(\d{1,2})\.(?=\s|$|~)/g, '$1.$2')
    .replace(/\s*~\s*/g, ' ~ ')
    .replace(/\s+/g, ' ')
    .trim();
}

function splitLabelAndBody(segment) {
  const idx = segment.indexOf(': ');
  if (idx > 0) {
    return {
      label: segment.slice(0, idx).trim(),
      body: segment.slice(idx + 2).trim()
    };
  }
  return { label: '', body: segment.trim() };
}

function splitTrailingNote(body) {
  const m = body.match(/^(.*?)\s*\(([^()]{4,})\)\s*$/);
  if (m) {
    return { main: m[1].trim(), note: m[2].trim() };
  }
  return { main: body.trim(), note: '' };
}

function parseScheduleLines(raw) {
  return String(raw || '')
    .split(/\s*\|\s*/)
    .filter(Boolean)
    .map(part => {
      const { label, body } = splitLabelAndBody(part);
      const compacted = compactKoreanDate(body);
      const { main, note } = splitTrailingNote(compacted);
      return {
        label: compactKoreanDate(label),
        dateText: main,
        note
      };
    });
}

function getPortalClass(portal) {
  if (portal.includes('진학')) return 'is-jinhak';
  if (portal.includes('유웨이')) return 'is-uway';
  return 'is-agency';
}

function getShortPortal(portal) {
  const p = String(portal || '');
  if (p.includes('진학')) return '진학';
  if (p.includes('유웨이')) return '유웨이';
  return p;
}

function hasCreditBankCaution(item) {
  const tags = (item.creditBankDocs && item.creditBankDocs.tags) || [];
  return (
    tags.includes('degree_only_general') ||
    tags.includes('credit_cert_rejected') ||
    tags.includes('pledge_or_alt') ||
    tags.includes('extra_deadline')
  );
}

const PARSED_GUIDES = RECRUIT_GUIDES_2027.map((item, tierIndex) => {
  const parsedEvents = (item.scheduleEvents || [])
    .map(ev => ({
      type: ev.type,
      label: ev.label,
      startMs: Date.parse(ev.start),
      endMs: Date.parse(ev.end)
    }))
    .filter(ev => !Number.isNaN(ev.startMs) && !Number.isNaN(ev.endMs));

  const searchHaystack = [
    item.univ,
    item.group,
    item.portal,
    item.applyPeriod,
    item.applyNote,
    item.docTarget,
    item.docPeriod,
    item.docMethod,
    item.docDetail,
    item.finalOriginalsDeadline,
    item.englishTrack.badge,
    item.englishTrack.scope,
    item.englishTrack.deadline,
    item.creditBankDocs.badge,
    item.creditBankDocs.general,
    item.creditBankDocs.bachelor,
    item.markingRule.badge,
    item.markingRule.text,
    item.filenameRule.badge,
    item.filenameRule.text,
    item.blindRule.badge,
    item.blindRule.text,
    item.commonDocs.appForm,
    item.commonDocs.completionForm,
    item.commonDocs.transcriptRule,
    item.commonDocs.studyPlan,
    item.commonDocs.englishTest,
    item.submissionChecklist ? item.submissionChecklist.appFormBadge : '',
    ...((item.submissionChecklist && item.submissionChecklist.items) || [])
  ]
    .join(' ')
    .toLowerCase();

  return {
    item,
    tierIndex,
    parsedEvents,
    applyLines: parseScheduleLines(item.applyPeriod),
    docLines: parseScheduleLines(item.docPeriod),
    finalLines: parseScheduleLines(item.finalOriginalsDeadline),
    portalCls: getPortalClass(item.portal),
    shortPortal: getShortPortal(item.portal),
    searchHaystack
  };
});

const STATIC_FILTER_CHIPS = [
  { key: 'ALL', label: '전체', count: RECRUIT_GUIDES_2027.length, isAlert: false, isFocus: false },
  {
    key: 'ENGLISH_REQ',
    label: '공인영어 반영·필수',
    count: RECRUIT_GUIDES_2027.filter(
      x => x.englishTrack.status === 'required_all' || x.englishTrack.status === 'required_partial'
    ).length,
    isAlert: false,
    isFocus: true
  },
  {
    key: 'APP_FORM_REQ',
    label: '입학원서 출력 포함',
    count: RECRUIT_GUIDES_2027.filter(
      x => x.submissionChecklist && x.submissionChecklist.appFormStatus === 'required'
    ).length,
    isAlert: false,
    isFocus: true
  },
  {
    key: 'CB_DEGREE_ONLY',
    label: '학은제 70학점 불가(학위만)',
    count: RECRUIT_GUIDES_2027.filter(x => x.creditBankDocs.tags.includes('degree_only_general')).length,
    isAlert: true,
    isFocus: false
  },
  {
    key: 'CB_PLEDGE',
    label: '학은제 서약서·추가제출',
    count: RECRUIT_GUIDES_2027.filter(
      x => x.creditBankDocs.tags.includes('pledge_or_alt') || x.creditBankDocs.tags.includes('extra_deadline')
    ).length,
    isAlert: false,
    isFocus: true
  },
  {
    key: 'CB_TRANSCRIPT_ONLY',
    label: '학은제 성적증명서만(일반)',
    count: RECRUIT_GUIDES_2027.filter(x => x.creditBankDocs.tags.includes('no_cert_70')).length,
    isAlert: false,
    isFocus: false
  },
  {
    key: 'MARKING',
    label: '★ 여백·상하단 기재',
    count: RECRUIT_GUIDES_2027.filter(x => x.markingRule.level !== 'none').length,
    isAlert: true,
    isFocus: false
  },
  {
    key: 'FILENAME',
    label: '파일명 지정',
    count: RECRUIT_GUIDES_2027.filter(x => x.filenameRule.level === 'strict').length,
    isAlert: true,
    isFocus: false
  },
  {
    key: 'MAIL',
    label: '등기우편·방문 포함',
    count: RECRUIT_GUIDES_2027.filter(x => x.docMethodCategory === 'mail' || x.docMethodCategory === 'mixed').length,
    isAlert: false,
    isFocus: false
  },
  {
    key: 'JINHAK',
    label: '진학어플라이',
    count: RECRUIT_GUIDES_2027.filter(x => x.portal.includes('진학')).length,
    isAlert: false,
    isFocus: false
  },
  {
    key: 'UWAY',
    label: '유웨이어플라이',
    count: RECRUIT_GUIDES_2027.filter(x => x.portal.includes('유웨이')).length,
    isAlert: false,
    isFocus: false
  }
];

function evaluateScheduleEvents(parsedEvents, filterType, nowMs) {
  const activeOrUpcoming = [];
  for (const ev of parsedEvents) {
    if (filterType && ev.type !== filterType) continue;
    if (nowMs <= ev.endMs) {
      const isOngoing = ev.startMs <= nowMs;
      activeOrUpcoming.push({
        type: ev.type,
        label: ev.label,
        isOngoing,
        startMs: ev.startMs,
        endMs: ev.endMs,
        targetMs: ev.endMs
      });
    }
  }

  if (activeOrUpcoming.length === 0) {
    const endedLabel =
      filterType === 'apply'
        ? '원서접수 마감'
        : filterType === 'doc'
        ? '서류제출 마감'
        : '전체 일정 종료';
    const shortEnded =
      filterType === 'apply' ? '접수 마감' : filterType === 'doc' ? '서류 마감' : '마감';
    return {
      state: 'ended',
      targetMs: Number.MAX_SAFE_INTEGER,
      toneClass: 'tone-ended',
      badgeText: endedLabel,
      compactBadgeText: endedLabel,
      shortText: shortEnded
    };
  }

  activeOrUpcoming.sort((a, b) => {
    if (a.targetMs !== b.targetMs) return a.targetMs - b.targetMs;
    if (a.isOngoing !== b.isOngoing) return a.isOngoing ? -1 : 1;
    const pa = EVENT_TYPE_PRIORITY[a.type] ?? 9;
    const pb = EVENT_TYPE_PRIORITY[b.type] ?? 9;
    return pa - pb;
  });

  const best = activeOrUpcoming[0];
  const endDays = calendarDaysDiff(nowMs, best.endMs);
  const endDtStr = formatShortDateTime(best.endMs);
  const endDStr = formatShortDate(best.endMs);

  let endDayPart;
  if (endDays <= 0) endDayPart = '오늘 마감';
  else if (endDays === 1) endDayPart = '내일 마감';
  else if (endDays === 2) endDayPart = '모레 마감';
  else endDayPart = `D-${endDays} 마감`;

  if (best.isOngoing) {
    let toneClass = 'tone-ongoing';
    if (endDays <= 1) toneClass = 'tone-urgent';
    else if (endDays <= 3) toneClass = 'tone-soon';

    const shortAction =
      best.type === 'apply' ? '접수중' : best.type === 'doc' ? '제출중' : '진행중';
    const shortText =
      endDays <= 3 ? `${shortAction} · ${endDayPart}` : `${shortAction} (~${endDStr})`;

    return {
      state: 'ongoing',
      targetMs: best.targetMs,
      toneClass,
      badgeText: `${best.label} 진행중 · ${endDayPart} (${endDtStr})`,
      compactBadgeText: `${best.label} 진행중\n${endDayPart} (${endDtStr})`,
      shortText
    };
  }

  const startDays = calendarDaysDiff(nowMs, best.startMs);
  const startDStr = formatShortDate(best.startMs);
  let startPart;
  if (startDays <= 0) startPart = '오늘 시작';
  else if (startDays === 1) startPart = '내일 시작';
  else if (startDays === 2) startPart = '모레 시작';
  else startPart = `${startDStr} 시작`;

  let toneClass = 'tone-upcoming';
  if (endDays <= 1) toneClass = 'tone-urgent';
  else if (startDays <= 2 || endDays <= 3) toneClass = 'tone-soon';

  const shortText =
    startDays <= 1 ? `${startPart} (~${endDStr})` : `${startDStr} 시작 (~${endDStr})`;

  return {
    state: 'upcoming',
    targetMs: best.targetMs,
    toneClass,
    badgeText: `${best.label} ${startPart} · ${endDayPart} (${endDtStr})`,
    compactBadgeText: `${best.label} ${startPart}\n${endDayPart} (${endDtStr})`,
    shortText
  };
}

export default {
  name: 'ApplicationDocsGuide',
  components: {
    AlertTriangle,
    ArrowUpDown,
    Calendar,
    ChevronDown,
    Clock,
    FileCheck2,
    FileText,
    Globe,
    GraduationCap,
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
      filterChips: STATIC_FILTER_CHIPS,
      alertsCollapsed: false,
      searchQuery: '',
      activeFilter: 'ALL',
      sortMode: 'doc', // 'doc' | 'upcoming' | 'apply' | 'tier'
      viewMode: 'table', // 'table' | 'cards'
      expandedIds: {},
      nowMs: Date.now(),
      _clockTimer: null,
      _syncNowHandler: null
    };
  },
  mounted() {
    this._syncNowHandler = () => {
      if (document.hidden) return;
      const now = Date.now();
      if (Math.floor(now / 60000) !== Math.floor(this.nowMs / 60000)) {
        this.nowMs = now;
      }
    };
    this._clockTimer = setInterval(this._syncNowHandler, 30000);
    document.addEventListener('visibilitychange', this._syncNowHandler);
    window.addEventListener('focus', this._syncNowHandler);
  },
  beforeUnmount() {
    if (this._clockTimer) {
      clearInterval(this._clockTimer);
      this._clockTimer = null;
    }
    if (this._syncNowHandler) {
      document.removeEventListener('visibilitychange', this._syncNowHandler);
      window.removeEventListener('focus', this._syncNowHandler);
      this._syncNowHandler = null;
    }
  },
  computed: {
    formattedNow() {
      const d = toKstDate(this.nowMs);
      const yyyy = d.getUTCFullYear();
      const mm = String(d.getUTCMonth() + 1).padStart(2, '0');
      const dd = String(d.getUTCDate()).padStart(2, '0');
      const day = WEEKDAYS_KO[d.getUTCDay()];
      const hh = String(d.getUTCHours()).padStart(2, '0');
      const min = String(d.getUTCMinutes()).padStart(2, '0');
      return `${yyyy}. ${mm}. ${dd}.(${day}) ${hh}:${min}`;
    },
    sortOptions() {
      return [
        { key: 'doc', label: '서류제출순' },
        { key: 'upcoming', label: '다가오는 일정순' },
        { key: 'apply', label: '원서접수순' },
        { key: 'tier', label: '대학 라인순' }
      ];
    },
    currentSortDescription() {
      if (this.sortMode === 'upcoming') {
        return '다가오는 일정순 (전체 일정 마감 빠른 순, 종료 하단)';
      }
      if (this.sortMode === 'apply') {
        return '원서접수순 (원서접수 마감 빠른 순, 접수 마감 하단)';
      }
      if (this.sortMode === 'doc') {
        return '서류제출순 (서류제출 마감 빠른 순, 서류 마감 하단)';
      }
      return '대학 라인순 (기본 편제 순서)';
    },
    filteredGuides() {
      let list = PARSED_GUIDES;

      if (this.activeFilter === 'ENGLISH_REQ') {
        list = list.filter(
          x =>
            x.item.englishTrack.status === 'required_all' ||
            x.item.englishTrack.status === 'required_partial'
        );
      } else if (this.activeFilter === 'APP_FORM_REQ') {
        list = list.filter(
          x => x.item.submissionChecklist && x.item.submissionChecklist.appFormStatus === 'required'
        );
      } else if (this.activeFilter === 'CB_DEGREE_ONLY') {
        list = list.filter(x => x.item.creditBankDocs.tags.includes('degree_only_general'));
      } else if (this.activeFilter === 'CB_PLEDGE') {
        list = list.filter(
          x =>
            x.item.creditBankDocs.tags.includes('pledge_or_alt') ||
            x.item.creditBankDocs.tags.includes('extra_deadline')
        );
      } else if (this.activeFilter === 'CB_TRANSCRIPT_ONLY') {
        list = list.filter(x => x.item.creditBankDocs.tags.includes('no_cert_70'));
      } else if (this.activeFilter === 'CB_CAUTION') {
        list = list.filter(x => hasCreditBankCaution(x.item));
      } else if (this.activeFilter === 'MARKING') {
        list = list.filter(x => x.item.markingRule.level !== 'none');
      } else if (this.activeFilter === 'FILENAME') {
        list = list.filter(x => x.item.filenameRule.level === 'strict');
      } else if (this.activeFilter === 'MAIL') {
        list = list.filter(x => x.item.docMethodCategory === 'mail' || x.item.docMethodCategory === 'mixed');
      } else if (this.activeFilter === 'JINHAK') {
        list = list.filter(x => x.item.portal.includes('진학'));
      } else if (this.activeFilter === 'UWAY') {
        list = list.filter(x => x.item.portal.includes('유웨이'));
      }

      const q = (this.searchQuery || '').trim().toLowerCase();
      if (!q) return list;

      return list.filter(x => x.searchHaystack.includes(q));
    },
    sortedAndFilteredGuides() {
      const nowMs = this.nowMs;
      const mode = this.sortMode;
      const primaryFilterType = mode === 'apply' ? 'apply' : mode === 'doc' ? 'doc' : null;

      const enriched = this.filteredGuides.map(entry => ({
        item: entry.item,
        tierIndex: entry.tierIndex,
        portalCls: entry.portalCls,
        shortPortal: entry.shortPortal,
        primary: evaluateScheduleEvents(entry.parsedEvents, primaryFilterType, nowMs),
        applyState: evaluateScheduleEvents(entry.parsedEvents, 'apply', nowMs),
        docState: evaluateScheduleEvents(entry.parsedEvents, 'doc', nowMs),
        applyLines: entry.applyLines,
        docLines: entry.docLines,
        finalLines: entry.finalLines
      }));

      if (mode === 'tier') {
        return enriched;
      }

      return enriched.sort((a, b) => {
        const aEnded = a.primary.state === 'ended';
        const bEnded = b.primary.state === 'ended';
        if (aEnded !== bEnded) return aEnded ? 1 : -1;

        if (!aEnded && a.primary.targetMs !== b.primary.targetMs) {
          return a.primary.targetMs - b.primary.targetMs;
        }

        return a.tierIndex - b.tierIndex;
      });
    },
    groupedGuideSections() {
      const rows = this.sortedAndFilteredGuides;
      if (!rows.length) return [];

      if (this.sortMode === 'tier') {
        return [
          {
            key: 'tier-all',
            showHeader: false,
            themeClass: '',
            dateLabel: '',
            relLabel: '',
            univSummary: '',
            rows
          }
        ];
      }

      const nowMs = this.nowMs;
      const groups = [];
      const byKey = new Map();
      let activeToneIdx = 0;

      for (const row of rows) {
        const isEnded = row.primary.state === 'ended';
        let key;
        let dateLabel;
        let relLabel;

        if (isEnded) {
          key = 'ENDED';
          dateLabel = '일정 마감';
          relLabel = '종료';
        } else {
          const d = toKstDate(row.primary.targetMs);
          const yyyy = d.getUTCFullYear();
          const mm = String(d.getUTCMonth() + 1).padStart(2, '0');
          const dd = String(d.getUTCDate()).padStart(2, '0');
          key = `${yyyy}-${mm}-${dd}`;
          dateLabel = `${d.getUTCMonth() + 1}. ${d.getUTCDate()}.(${WEEKDAYS_KO[d.getUTCDay()]})`;

          const days = calendarDaysDiff(nowMs, row.primary.targetMs);
          if (days <= 0) relLabel = '오늘 마감';
          else if (days === 1) relLabel = '내일 마감';
          else if (days === 2) relLabel = '모레 마감';
          else relLabel = `D-${days} 마감`;
        }

        if (!byKey.has(key)) {
          const themeClass = isEnded ? 'group-tone-ended' : `group-tone-${activeToneIdx % 6}`;
          if (!isEnded) activeToneIdx += 1;
          const groupObj = {
            key,
            showHeader: true,
            themeClass,
            dateLabel,
            relLabel,
            univSummary: '',
            rows: []
          };
          byKey.set(key, groupObj);
          groups.push(groupObj);
        }
        byKey.get(key).rows.push(row);
      }

      for (const g of groups) {
        g.univSummary = g.rows.map(r => r.item.univ.replace(/대학교/g, '대')).join(' · ');
      }
      return groups;
    },
    allExpanded() {
      if (!this.sortedAndFilteredGuides.length) return false;
      return this.sortedAndFilteredGuides.every(row => !!this.expandedIds[row.item.id]);
    }
  },
  methods: {
    applyAlertFilter(blockId) {
      if (blockId === 'marking') this.activeFilter = 'MARKING';
      else if (blockId === 'filename') this.activeFilter = 'FILENAME';
      else if (blockId === 'credit_bank_tips') this.activeFilter = 'CB_CAUTION';
      this.searchQuery = '';
    },
    resetFilters() {
      this.activeFilter = 'ALL';
      this.searchQuery = '';
      this.sortMode = 'doc';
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
      for (const row of this.sortedAndFilteredGuides) {
        updated[row.item.id] = nextState;
      }
      this.expandedIds = updated;
    },
    splitChecklistItem(raw) {
      const text = String(raw || '').trim();
      const match = text.match(/^([①②③④⑤⑥⑦⑧⑨⑩])\s*(.*)$/);
      if (match) {
        return { num: match[1], body: match[2] };
      }
      return { num: '•', body: text };
    }
  }
};
</script>

<style scoped src="../styles/ApplicationDocsGuide.css"></style>
