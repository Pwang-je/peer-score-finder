<template>
  <div class="results-board-container">
    <!-- 1. 상단 타이틀 & 뷰 전환 헤더 -->
    <div class="board-header-card">
      <div class="board-title-group">
        <h2 class="board-title">
          <span>2026학년도 편입 전형 결과 및 합격 현황판</span>
        </h2>
        <p class="board-subtitle">
          토익·특성화 및 기회균형 학생별 전형 및 전체 결과(1차, 예비, 최종합격 및 등록) 일괄 관리
        </p>
      </div>

      <div class="board-actions">
        <!-- 보기 모드 전환 탭 (전체 빠른 표 우선) -->
        <div class="view-mode-toggle">
          <button
            :class="['view-toggle-btn', viewMode === 'table' ? 'active' : '']"
            @click="viewMode = 'table'"
            title="스프레드시트형 전체 빠른 표로 보기"
          >
            <Table :size="15" :stroke-width="2" />
            <span>전체 빠른 표</span>
          </button>
          <button
            :class="['view-toggle-btn', viewMode === 'grouped' ? 'active' : '']"
            @click="viewMode = 'grouped'"
            title="학생별 지원 대학 묶어서 보기"
          >
            <Users :size="15" :stroke-width="2" />
            <span>학생별 묶어보기</span>
          </button>
        </div>

        <button @click="loadData" class="btn-refresh" :disabled="loading" title="최신 상태 새로고침">
          <RotateCw :size="14" :class="{ 'spin': loading }" :stroke-width="2" />
          <span>새로고침</span>
        </button>
      </div>
    </div>

    <!-- 2-1. 토익 · 공인영어 지원 현황 (독립 카드, 기본 접힘) -->
    <div class="counsel-summary-section is-toeic">
      <div
        class="counsel-section-bar is-clickable"
        @click="toeicCollapsed = !toeicCollapsed"
      >
        <div class="counsel-section-title-wrap">
          <span class="counsel-tone-tag toeic">TOEIC</span>
          <span class="counsel-section-title">토익 · 공인영어 지원 현황</span>
          <div class="counsel-header-stats">
            <span class="counsel-count-pill">{{ toeicCounts.total }}명</span>
            <span class="counsel-mini-stat toeic-primary">토익전형·필수 {{ toeicCounts.primary }}</span>
            <span class="counsel-mini-stat toeic-secondary">일부반영·최저 {{ toeicCounts.secondary }}</span>
            <span class="counsel-mini-stat neutral">미지원 {{ toeicCounts.none }}</span>
          </div>
        </div>
        <button
          type="button"
          class="counsel-collapse-btn"
          @click.stop="toeicCollapsed = !toeicCollapsed"
        >
          <span>{{ toeicCollapsed ? '펼치기' : '접기' }}</span>
          <ChevronDown
            :size="14"
            :stroke-width="2"
            :style="{ transform: toeicCollapsed ? 'rotate(0deg)' : 'rotate(180deg)', transition: 'transform 0.15s ease' }"
          />
        </button>
      </div>

      <div v-if="!toeicCollapsed" class="counsel-card">
        <div class="counsel-panel-header">
          <div class="counsel-filter-pills">
            <button
              type="button"
              :class="['counsel-pill-btn', { active: toeicFilter === 'ALL' }]"
              @click="toeicFilter = 'ALL'"
            >
              전체 {{ toeicCounts.total }}
            </button>
            <button
              type="button"
              :class="['counsel-pill-btn', { active: toeicFilter === 'PRIMARY' }]"
              @click="toeicFilter = 'PRIMARY'"
            >
              토익전형·필수 {{ toeicCounts.primary }}
            </button>
            <button
              type="button"
              :class="['counsel-pill-btn', { active: toeicFilter === 'SECONDARY' }]"
              @click="toeicFilter = 'SECONDARY'"
            >
              일부반영·최저 {{ toeicCounts.secondary }}
            </button>
            <button
              type="button"
              :class="['counsel-pill-btn', { active: toeicFilter === 'UNAPPLIED' }]"
              @click="toeicFilter = 'UNAPPLIED'"
            >
              미지원 {{ toeicCounts.none }}
            </button>
          </div>

          <button
            type="button"
            class="counsel-sort-btn"
            @click="toeicSort = toeicSort === 'SCORE' ? 'STATUS' : 'SCORE'"
            title="정렬 기준 전환"
          >
            정렬: {{ toeicSort === 'SCORE' ? '점수순' : '지원여부순' }}
          </button>
        </div>

        <div class="counsel-table-wrap is-expanded">
          <table class="counsel-clean-table">
            <thead>
              <tr>
                <th style="width: 220px;">학생</th>
                <th style="width: 155px;">어학 점수 · 메모</th>
                <th style="width: 120px;">지원 여부</th>
                <th>토익 반영 대학 · 학과 내역</th>
              </tr>
            </thead>
            <tbody>
              <tr v-if="filteredToeicRows.length === 0">
                <td colspan="4" class="counsel-empty-cell">해당 조건의 학생이 없습니다.</td>
              </tr>
              <tr
                v-for="row in filteredToeicRows"
                :key="row.student_name"
                :class="['counsel-row', { 'is-focused': focusedStudentName === row.student_name }]"
              >
                <td>
                  <div class="counsel-student-inline">
                    <button
                      type="button"
                      class="counsel-student-link"
                      :title="`${row.student_name} 학생별 지원 현황 페이지로 이동`"
                      @click="$emit('select-student', row.student_name)"
                    >
                      {{ row.student_name }}
                    </button>
                    <span
                      :class="['type-badge', row.track === '학사' ? 'bac' : 'gen']"
                    >
                      {{ row.track }}
                    </span>
                    <span
                      :class="['dept-badge', getDeptBadgeClass(row.department)]"
                    >
                      {{ row.deptLabel }}
                    </span>
                    <button
                      type="button"
                      class="counsel-filter-icon-btn"
                      :class="{ active: focusedStudentName === row.student_name }"
                      :title="focusedStudentName === row.student_name ? '표 필터 해제' : `${row.student_name} 아래 표에서 모아보기`"
                      @click="toggleStudentFilter(row.student_name)"
                    >
                      표
                    </button>
                  </div>
                </td>
                <td>
                  <div class="counsel-score-inline">
                    <span :class="['toeic-score-badge', row.scoreTierClass]">
                      {{ row.displayScore }}
                    </span>
                    <span
                      v-for="(note, idx) in row.langMemoLines"
                      :key="idx"
                      class="counsel-lang-memo"
                    >
                      {{ note }}
                    </span>
                  </div>
                </td>
                <td>
                  <span :class="['toeic-status-pill', row.statusType]">
                    {{ row.statusLabel }}
                  </span>
                </td>
                <td>
                  <div v-if="row.matchedApps.length > 0" class="counsel-app-list">
                    <span
                      v-for="m in row.matchedApps"
                      :key="m.id"
                      :class="['counsel-app-item', m.tier]"
                    >
                      <strong>{{ m.shortUniv }}</strong>
                      <span class="app-item-major">{{ m.major }}</span>
                      <span class="app-item-rule">{{ m.shortBadge }}</span>
                    </span>
                  </div>
                  <span v-else class="counsel-unapplied-hint">
                    {{ row.langMemoLines.length > 0 ? '모집요강 표 내 토익전형 원서 미등록' : '해당 없음' }}
                  </span>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>

    <!-- 2-2. 특성화 전형 지원 현황 (독립 카드, 기본 접힘) -->
    <div class="counsel-summary-section is-spec">
      <div
        class="counsel-section-bar is-clickable"
        @click="specCollapsed = !specCollapsed"
      >
        <div class="counsel-section-title-wrap">
          <span class="counsel-tone-tag spec">특성화</span>
          <span class="counsel-section-title">특성화 전형 지원 현황</span>
          <div class="counsel-header-stats">
            <span class="counsel-count-pill">학생 {{ specializedStudents.length }}명</span>
            <span class="counsel-mini-stat spec-univ">모집 {{ specializedUnivCount }}개교</span>
          </div>
        </div>
        <button
          type="button"
          class="counsel-collapse-btn"
          @click.stop="specCollapsed = !specCollapsed"
        >
          <span>{{ specCollapsed ? '펼치기' : '접기' }}</span>
          <ChevronDown
            :size="14"
            :stroke-width="2"
            :style="{ transform: specCollapsed ? 'rotate(0deg)' : 'rotate(180deg)', transition: 'transform 0.15s ease' }"
          />
        </button>
      </div>

      <div v-if="!specCollapsed" class="counsel-card">
        <div class="counsel-panel-header spec-panel-header">
          <div class="counsel-filter-pills">
            <button
              v-if="activeSpecStudent && activeSpecStudent.specProfile"
              type="button"
              :class="['counsel-pill-btn', { active: specUnivFilter === 'MATCH' }]"
              @click="specUnivFilter = 'MATCH'"
            >
              지원가능 학과만
            </button>
            <button
              type="button"
              :class="['counsel-pill-btn', { active: specUnivFilter === 'ALL' || (specUnivFilter === 'MATCH' && !(activeSpecStudent && activeSpecStudent.specProfile)) }]"
              @click="specUnivFilter = 'ALL'"
            >
              전체 {{ specializedUnivList.length }}
            </button>
            <button
              type="button"
              :class="['counsel-pill-btn', { active: specUnivFilter === 'APPLIED' }]"
              @click="specUnivFilter = 'APPLIED'"
            >
              지원·타전형만
            </button>
          </div>

          <div v-if="activeSpecStudent && activeSpecStudent.specProfile" class="spec-legend">
            <span class="spec-legend-item"><i class="spec-dot is-ok"></i>지원 가능</span>
            <span class="spec-legend-item"><i class="spec-dot is-cond"></i>확인 필요</span>
            <span class="spec-legend-item"><i class="spec-dot is-no"></i>불가</span>
            <span class="spec-legend-tip">학과에 마우스를 올리면 판정 근거가 보입니다</span>
          </div>
        </div>

        <!-- 특성화 상담 메모 학생 선택 바 -->
        <div class="spec-student-strip">
          <div v-if="specializedStudents.length === 0" class="counsel-empty-inline">
            특성화 메모 또는 지원 내역이 있는 학생이 없습니다.
          </div>
          <div
            v-else
            v-for="st in specializedStudents"
            :key="st.student_name"
            :class="['spec-student-card', { active: activeSpecStudent && activeSpecStudent.student_name === st.student_name }]"
            @click="selectedSpecStudentName = st.student_name"
          >
            <div class="spec-student-card-top">
              <div class="spec-student-name-wrap">
                <button
                  type="button"
                  class="counsel-student-link"
                  :title="`${st.student_name} 학생별 지원 현황 페이지로 이동`"
                  @click.stop="$emit('select-student', st.student_name)"
                >
                  {{ st.student_name }}
                </button>
                <button
                  type="button"
                  class="counsel-filter-icon-btn"
                  :class="{ active: focusedStudentName === st.student_name }"
                  :title="focusedStudentName === st.student_name ? '표 필터 해제' : `${st.student_name} 아래 표에서 모아보기`"
                  @click.stop="toggleStudentFilter(st.student_name)"
                >
                  표
                </button>
                <span v-if="st.specMemoLine" class="spec-memo-tag">{{ st.specMemoLine }}</span>
                <span v-if="st.gpa_score" class="spec-stat-tag">학점 {{ st.gpa_score }}</span>
                <span v-if="st.toeic_score" class="spec-stat-tag">토익 {{ st.toeic_score }}</span>
              </div>
              <span :class="['spec-summary-badge', st.specApps.length > 0 ? 'applied' : 'pending']">
                {{ st.specApps.length > 0 ? `특성화 ${st.specApps.length}곳 지원` : `특성화 미지원 · 타전형 ${st.otherApps.length}곳` }}
              </span>
            </div>
            <div v-if="st.specApps.length > 0" class="spec-applied-inline">
              특성화 지원:
              <strong v-for="(sa, idx) in st.specApps" :key="sa.id">
                {{ idx > 0 ? ', ' : '' }}{{ shortenUnivName(sa.univ) }} · {{ sa.major }}
              </strong>
            </div>
          </div>
        </div>

        <div v-if="activeSpecStudent && activeSpecStudent.specProfile" class="spec-criteria-hint-bar">
          <span class="spec-criteria-label">기준학과 판정</span>
          <strong class="spec-criteria-value">{{ activeSpecStudent.specProfile.label }}</strong>
          <span class="spec-criteria-desc">{{ activeSpecStudent.specProfile.description }}</span>
        </div>

        <!-- 특성화 모집 대학 및 학생별 지원 여부 체크리스트 -->
        <div class="counsel-table-wrap spec-catalog-wrap is-expanded">
          <table class="counsel-clean-table">
            <thead>
              <tr>
                <th style="width: 170px;">모집 대학</th>
                <th>특성화 모집 학과 · 정원</th>
                <th style="width: 240px; text-align: right;">
                  {{ activeSpecStudent ? `${activeSpecStudent.student_name} 지원 여부` : '지원 여부' }}
                </th>
              </tr>
            </thead>
            <tbody>
              <tr v-if="filteredSpecializedUnivList.length === 0">
                <td colspan="3" class="counsel-empty-cell">조건에 맞는 특성화 모집 대학이 없습니다.</td>
              </tr>
              <tr
                v-for="u in filteredSpecializedUnivList"
                :key="u.univ"
                :class="['counsel-row', { 'is-spec-applied': u.studentStatus === 'SPEC_APPLIED', 'is-spec-other': u.studentStatus === 'OTHER_APPLIED', 'is-spec-dim': activeSpecStudent && activeSpecStudent.specProfile && !u.hasEligibleMatch && u.studentStatus !== 'SPEC_APPLIED' }]"
              >
                <td>
                  <div class="spec-univ-inline">
                    <strong class="spec-univ-name">{{ shortenUnivName(u.univ) }}</strong>
                    <span class="spec-univ-quota">{{ u.totalQuota }}명</span>
                  </div>
                </td>
                <td>
                  <div v-if="activeSpecStudent && activeSpecStudent.specProfile" class="spec-majors-grouped">
                    <div v-if="u.okUnits.length" class="spec-major-group is-ok">
                      <span
                        v-for="(item, idx) in u.okUnits"
                        :key="'ok' + idx"
                        :class="['spec-major-chip', 'is-ok', { 'is-current': item.isCurrent }]"
                        :title="item.detailTitle || item.label"
                      >{{ item.label }}<em>{{ item.quota }}</em></span>
                    </div>
                    <div v-if="u.condUnits.length" class="spec-major-group is-cond">
                      <span
                        v-for="(item, idx) in u.condUnits"
                        :key="'cd' + idx"
                        :class="['spec-major-chip', 'is-cond', { 'is-current': item.isCurrent }]"
                        :title="item.detailTitle || item.label"
                      >{{ item.label }}<em>{{ item.quota }}</em><small v-if="item.badgeText">{{ item.badgeText }}</small></span>
                    </div>
                    <div
                      v-for="(g, gi) in u.noGroups"
                      :key="'no' + gi"
                      class="spec-major-group is-no"
                    >
                      <span
                        v-for="(item, idx) in g.items"
                        :key="idx"
                        :class="['spec-major-chip', 'is-no', { 'is-current': item.isCurrent }]"
                        :title="item.detailTitle || item.label"
                      >{{ item.label }}<em>{{ item.quota }}</em></span>
                      <span class="spec-no-reason">{{ g.reason }}</span>
                    </div>
                  </div>
                  <div v-else class="spec-majors-grouped">
                    <div class="spec-major-group">
                      <span
                        v-for="(item, idx) in u.units"
                        :key="idx"
                        :class="['spec-major-chip', { 'is-current': item.isCurrent }]"
                        :title="item.detailTitle || item.label"
                      >{{ item.label }}<em>{{ item.quota }}</em></span>
                    </div>
                  </div>
                </td>
                <td style="text-align: right;">
                  <div v-if="activeSpecStudent" class="spec-status-inline">
                    <template v-if="u.studentStatus === 'SPEC_APPLIED'">
                      <span class="spec-applied-major">{{ u.studentApp.major }}</span>
                      <span class="spec-status-pill applied">특성화 지원</span>
                    </template>
                    <template v-else-if="u.studentStatus === 'OTHER_APPLIED'">
                      <span class="spec-applied-major">{{ u.studentApp.major }}</span>
                      <button
                        type="button"
                        class="spec-status-pill other is-clickable"
                        :title="`${activeSpecStudent.student_name} · ${u.univ} — 클릭하여 특성화 학과로 변경`"
                        @click.stop="openMajorEditor($event, { mode: 'edit', app: u.studentApp, studentDepartment: activeSpecStudent.department, forceApplyType: '특성화' })"
                      >
                        타전형({{ u.studentApp.apply_type }})
                        <Pencil :size="10" :stroke-width="2" />
                      </button>
                    </template>
                    <template v-else-if="u.studentStatus === 'SKIPPED'">
                      <span class="spec-status-pill skipped">지원안함</span>
                    </template>
                    <template v-else>
                      <button
                        type="button"
                        class="spec-quick-add-btn"
                        :title="`${activeSpecStudent.student_name} · ${u.univ} 특성화 원서 추가`"
                        @click.stop="openMajorEditor($event, { mode: 'add', studentName: activeSpecStudent.student_name, univ: u.univ, studentDepartment: activeSpecStudent.department, forceApplyType: '특성화' })"
                      >
                        미지원 · +담기
                      </button>
                    </template>
                  </div>
                  <span v-else class="counsel-empty-inline">-</span>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>

    <!-- 2-3. 기회균형 전형 지원 현황 (독립 카드, 기본 접힘) -->
    <div class="counsel-summary-section is-opp">
      <div
        class="counsel-section-bar is-clickable"
        @click="oppCollapsed = !oppCollapsed"
      >
        <div class="counsel-section-title-wrap">
          <span class="counsel-tone-tag opp">기회균형</span>
          <span class="counsel-section-title">기회균형 전형 지원 현황</span>
          <div class="counsel-header-stats">
            <span class="counsel-count-pill">학생 {{ opportunityStudents.length }}명</span>
            <span class="counsel-mini-stat opp-univ">모집 {{ opportunityUnivCount }}개교</span>
          </div>
        </div>
        <button
          type="button"
          class="counsel-collapse-btn"
          @click.stop="oppCollapsed = !oppCollapsed"
        >
          <span>{{ oppCollapsed ? '펼치기' : '접기' }}</span>
          <ChevronDown
            :size="14"
            :stroke-width="2"
            :style="{ transform: oppCollapsed ? 'rotate(0deg)' : 'rotate(180deg)', transition: 'transform 0.15s ease' }"
          />
        </button>
      </div>

      <div v-if="!oppCollapsed" class="counsel-card">
        <div class="counsel-panel-header">
          <div class="counsel-filter-pills">
            <button
              type="button"
              :class="['counsel-pill-btn', { active: oppUnivFilter === 'ALL' }]"
              @click="oppUnivFilter = 'ALL'"
            >
              전체 {{ opportunityUnivList.length }}
            </button>
            <button
              type="button"
              :class="['counsel-pill-btn', { active: oppUnivFilter === 'APPLIED' }]"
              @click="oppUnivFilter = 'APPLIED'"
            >
              지원·타전형만
            </button>
          </div>
          <span class="opp-header-hint">상담 메모에 ‘기회균형/기균’이 있거나 기회균형 원서가 있는 학생</span>
        </div>

        <!-- 기회균형 학생 선택 바 -->
        <div class="spec-student-strip">
          <div v-if="opportunityStudents.length === 0" class="counsel-empty-inline">
            기회균형 메모 또는 지원 내역이 있는 학생이 없습니다.
          </div>
          <div
            v-else
            v-for="st in opportunityStudents"
            :key="st.student_name"
            :class="['spec-student-card', 'is-opp', { active: activeOppStudent && activeOppStudent.student_name === st.student_name }]"
            @click="selectedOppStudentName = st.student_name"
          >
            <div class="spec-student-card-top">
              <div class="spec-student-name-wrap">
                <button
                  type="button"
                  class="counsel-student-link"
                  :title="`${st.student_name} 학생별 지원 현황 페이지로 이동`"
                  @click.stop="$emit('select-student', st.student_name)"
                >
                  {{ st.student_name }}
                </button>
                <button
                  type="button"
                  class="counsel-filter-icon-btn"
                  :class="{ active: focusedStudentName === st.student_name }"
                  :title="focusedStudentName === st.student_name ? '표 필터 해제' : `${st.student_name} 아래 표에서 모아보기`"
                  @click.stop="toggleStudentFilter(st.student_name)"
                >
                  표
                </button>
                <span v-if="st.oppMemoLine" class="spec-memo-tag">{{ st.oppMemoLine }}</span>
                <span v-if="st.gpa_score" class="spec-stat-tag">학점 {{ st.gpa_score }}</span>
                <span v-if="st.toeic_score" class="spec-stat-tag">토익 {{ st.toeic_score }}</span>
              </div>
              <span :class="['spec-summary-badge', st.oppApps.length > 0 ? 'applied' : 'pending']">
                {{ st.oppApps.length > 0 ? `기회균형 ${st.oppApps.length}곳 지원` : `기회균형 미지원 · 타전형 ${st.otherApps.length}곳` }}
              </span>
            </div>
            <div v-if="st.oppApps.length > 0" class="spec-applied-inline">
              기회균형 지원:
              <strong v-for="(oa, idx) in st.oppApps" :key="oa.id">
                {{ idx > 0 ? ', ' : '' }}{{ shortenUnivName(oa.univ) }} · {{ oa.major }}
              </strong>
            </div>
          </div>
        </div>

        <!-- 기회균형 모집 대학 및 학생별 지원 여부 -->
        <div class="counsel-table-wrap spec-catalog-wrap is-expanded">
          <table class="counsel-clean-table">
            <thead>
              <tr>
                <th style="width: 170px;">모집 대학</th>
                <th>기회균형 모집 학과 · 정원</th>
                <th style="width: 240px; text-align: right;">
                  {{ activeOppStudent ? `${activeOppStudent.student_name} 지원 여부` : '지원 여부' }}
                </th>
              </tr>
            </thead>
            <tbody>
              <tr v-if="filteredOpportunityUnivList.length === 0">
                <td colspan="3" class="counsel-empty-cell">조건에 맞는 기회균형 모집 대학이 없습니다.</td>
              </tr>
              <tr
                v-for="u in filteredOpportunityUnivList"
                :key="u.univ"
                :class="['counsel-row', { 'is-opp-applied': u.studentStatus === 'OPP_APPLIED', 'is-spec-other': u.studentStatus === 'OTHER_APPLIED' }]"
              >
                <td>
                  <div class="spec-univ-inline">
                    <strong class="spec-univ-name">{{ shortenUnivName(u.univ) }}</strong>
                    <span class="spec-univ-quota">{{ u.totalQuota }}명</span>
                  </div>
                </td>
                <td>
                  <div class="spec-majors-inline">
                    <span
                      v-for="(item, idx) in u.units"
                      :key="idx"
                      :class="['spec-major-item', { 'is-opp-current': item.isCurrent }]"
                      :title="`${item.label} (${item.quota})`"
                    >
                      {{ item.label }} <b>{{ item.quota }}</b>
                    </span>
                  </div>
                </td>
                <td style="text-align: right;">
                  <div v-if="activeOppStudent" class="spec-status-inline">
                    <template v-if="u.studentStatus === 'OPP_APPLIED'">
                      <span class="spec-applied-major">{{ u.studentApp.major }}</span>
                      <span class="spec-status-pill opp-applied">기회균형 지원</span>
                    </template>
                    <template v-else-if="u.studentStatus === 'OTHER_APPLIED'">
                      <span class="spec-applied-major">{{ u.studentApp.major }}</span>
                      <button
                        type="button"
                        class="spec-status-pill other is-clickable"
                        :title="`${activeOppStudent.student_name} · ${u.univ} — 클릭하여 기회균형 학과로 변경`"
                        @click.stop="openMajorEditor($event, { mode: 'edit', app: u.studentApp, studentDepartment: activeOppStudent.department, forceApplyType: '기회균형' })"
                      >
                        타전형({{ u.studentApp.apply_type }})
                        <Pencil :size="10" :stroke-width="2" />
                      </button>
                    </template>
                    <template v-else-if="u.studentStatus === 'SKIPPED'">
                      <span class="spec-status-pill skipped">지원안함</span>
                    </template>
                    <template v-else>
                      <button
                        type="button"
                        class="spec-quick-add-btn"
                        :title="`${activeOppStudent.student_name} · ${u.univ} 기회균형 원서 추가`"
                        @click.stop="openMajorEditor($event, { mode: 'add', studentName: activeOppStudent.student_name, univ: u.univ, studentDepartment: activeOppStudent.department, forceApplyType: '기회균형' })"
                      >
                        미지원 · +담기
                      </button>
                    </template>
                  </div>
                  <span v-else class="counsel-empty-inline">-</span>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>

    <!-- 2-4. 📅 주간 원서접수 / 서류제출 마감 캘린더 (전체 빠른 표 위, 학교별 필터) -->
    <WeeklyDeadlineCalendar type="doc" :applied-count-by-univ="appliedCountByUniv" />

    <!-- 3. 검색 및 필터 툴바 -->
    <div class="filter-toolbar">
      <div class="search-left-group">
        <div class="search-box">
          <Search :size="16" :stroke-width="2" color="#64748b" />
          <input
            v-model="searchKeyword"
            type="text"
            placeholder="학생 이름, 지원 대학, 학과명 검색..."
            @input="focusedStudentName = ''"
          />
        </div>
        <div v-if="focusedStudentName" class="focused-student-chip">
          <span>학생 고정: <strong>{{ focusedStudentName }}</strong></span>
          <button type="button" @click="focusedStudentName = ''" title="학생 고정 해제">
            <X :size="12" :stroke-width="2.4" />
          </button>
        </div>
        <button
          v-if="viewMode === 'table'"
          type="button"
          :class="['zero-apps-filter-btn', { active: onlyZeroApps }]"
          @click="onlyZeroApps = !onlyZeroApps"
          title="아직 원서가 1곳도 등록되지 않은 학생만 모아보기"
        >
          <span>원서 0곳 학생만</span>
          <span class="zero-apps-count">{{ zeroAppsStudentCount }}명</span>
        </button>
        <button
          v-if="viewMode === 'table'"
          type="button"
          :class="['matrix-transpose-btn', { active: matrixTransposed }]"
          @click="toggleMatrixTransposed"
          :title="matrixTransposed ? '가로: 대학 / 세로: 학생으로 되돌리기' : '가로: 학생 / 세로: 대학으로 바꾸기'"
        >
          <ArrowLeftRight :size="13" :stroke-width="2.2" />
          <span>{{ matrixTransposed ? '가로 학생 · 세로 대학' : '가로 대학 · 세로 학생' }}</span>
        </button>
      </div>

      <div class="filter-group">
        <!-- 구분 필터 (학사 / 일반) -->
        <select v-model="filterTrack" class="filter-select">
          <option value="ALL">전체 구분</option>
          <option value="학사">학사편입</option>
          <option value="일반">일반편입</option>
        </select>

        <!-- 계열 필터 -->
        <select v-model="filterDept" class="filter-select">
          <option value="ALL">전체 계열</option>
          <option value="자연">자연계열</option>
          <option value="인문">인문계열</option>
        </select>

        <!-- 1차 결과 필터 -->
        <select v-model="filterStage1" class="filter-select">
          <option value="ALL">1차 결과: 전체</option>
          <option value="대기">1차 대기</option>
          <option value="합격">1차 합격</option>
          <option value="불합격">1차 불합격</option>
          <option value="해당없음">1차 해당없음</option>
        </select>

        <!-- 최종 결과 필터 -->
        <select v-model="filterFinal" class="filter-select">
          <option value="ALL">최종 결과: 전체</option>
          <option value="대기">최종 대기</option>
          <option value="최초합">최초합</option>
          <option value="예비">예비대기</option>
          <option value="추가합">추가합</option>
          <option value="불합격">불합격</option>
          <option value="ENROLLED">최종 등록생만</option>
        </select>
      </div>
    </div>

    <!-- 4. [모드 A] 스프레드시트형 매트릭스 빠른 표 (행: 학생, 열: 지원 대학) -->
    <div v-if="viewMode === 'table'" class="table-card matrix-table-card">
      <div v-if="focusedUniv || onlyZeroApps" class="matrix-focus-banner">
        <div class="matrix-focus-left">
          <template v-if="focusedUniv">
            <span class="matrix-focus-badge">{{ focusedUniv }}</span>
            <span class="matrix-focus-summary">
              미입력(-) <strong>{{ getMatrixUnivMissingCount(focusedUniv) }}명</strong>
              <span v-if="onlyZeroApps" class="matrix-focus-sub-tag">· 원서 0곳 포함</span>
            </span>
            <span class="matrix-focus-hint">‘지원안함(X)’ 학생은 제외 · 빈 칸에서 바로 +추가 또는 X 처리</span>
          </template>
          <template v-else>
            <span class="matrix-focus-badge is-zero">원서 미등록(0곳)</span>
            <span class="matrix-focus-summary">
              총 <strong>{{ matrixStudentRows.length }}명</strong>
            </span>
            <span class="matrix-focus-hint">대학 이름 열을 클릭하면 해당 대학 미입력 학생만 따로 볼 수 있습니다</span>
          </template>
        </div>

        <div class="matrix-focus-actions">
          <button
            type="button"
            class="matrix-focus-copy-btn"
            @click="copyMissingStudents"
            title="해당 학생 이름을 클립보드에 복사"
          >
            <Copy :size="13" :stroke-width="2" />
            <span>명단 복사</span>
          </button>
          <button
            type="button"
            class="matrix-focus-clear-btn"
            @click="clearMatrixFocus"
            title="필터 해제"
          >
            <X :size="13" :stroke-width="2.2" />
            <span>해제</span>
          </button>
        </div>
      </div>
      <div v-else class="matrix-tip-strip">
        <span>💡 대학 이름{{ matrixTransposed ? '' : ' 열' }}을 클릭하면 해당 대학 <strong>미입력(-) 학생</strong>만 바로 모아보고 <code>+추가</code>·<code>지원안함(X)</code> 처리할 수 있습니다.</span>
      </div>

      <!-- 🏫 학교 골라보기: 체크한 학교만 표에 표시 -->
      <div :class="['matrix-univ-pick-bar', { 'is-active': pickedUnivs.length > 0 }]">
        <span class="mupb-label">
          <School :size="13" :stroke-width="2.1" />
          <span>학교 골라보기</span>
        </span>

        <template v-if="pickedUnivs.length > 0">
          <span class="mupb-count">{{ pickedVisibleCount }} / {{ matrixAllUnivColumns.length }}개교 표시 중</span>
          <span v-for="u in pickedUnivs" :key="u" class="mupb-chip">
            <span>{{ u }}</span>
            <button type="button" class="mupb-chip-x" :title="`${u} 선택 해제`" @click="togglePickedUniv(u)">
              <X :size="11" :stroke-width="2.4" />
            </button>
          </span>
        </template>
        <span v-else class="mupb-hint">표 머리의 학교 이름 옆 체크박스를 누르면 체크한 학교만 표시됩니다.</span>

        <div class="mupb-actions">
          <div class="mupb-dropdown-wrap">
            <button
              type="button"
              :class="['mupb-btn', { active: showUnivPicker }]"
              @click="showUnivPicker = !showUnivPicker"
            >
              <Plus :size="12" :stroke-width="2.4" />
              <span>{{ pickedUnivs.length > 0 ? '학교 추가' : '목록에서 고르기' }}</span>
            </button>
            <div v-if="showUnivPicker" class="mupb-dropdown-backdrop" @click="showUnivPicker = false"></div>
            <div v-if="showUnivPicker" class="mupb-dropdown">
              <label
                v-for="col in matrixAllUnivColumns"
                :key="col.univ"
                :class="['mupb-option', { 'is-picked': isUnivPicked(col.univ) }]"
              >
                <input type="checkbox" :checked="isUnivPicked(col.univ)" @change="togglePickedUniv(col.univ)" />
                <span class="mupb-option-name">{{ col.univ }}</span>
                <span v-if="col.missingCount > 0" class="mupb-option-meta">미입력 {{ col.missingCount }}</span>
              </label>
            </div>
          </div>
          <button
            v-if="pickedUnivs.length > 0"
            type="button"
            class="mupb-btn is-reset"
            @click="clearPickedUnivs"
          >
            <RotateCw :size="12" :stroke-width="2.2" />
            <span>전체 학교 보기</span>
          </button>
        </div>
      </div>

      <div class="results-table-wrap">
        <table class="results-table matrix-table">
          <!-- 전치 모드 헤더: 가로 = 학생 -->
          <thead v-if="matrixTransposed">
            <tr>
              <th class="matrix-sticky-univ matrix-col-header">
                대학 \ 학생
              </th>
              <th
                v-for="row in matrixStudentRows"
                :key="row.student_name"
                class="matrix-col-header matrix-student-th"
              >
                <div class="matrix-student-th-inner">
                  <span class="matrix-student-info">
                    <button
                      type="button"
                      class="student-name-link"
                      :title="`${row.student_name} 학생별 지원 현황 페이지로 이동`"
                      @click.stop="$emit('select-student', row.student_name)"
                    >
                      {{ row.student_name }}
                    </button>
                    <span v-if="row.enrolledUniv" class="enrolled-indicator" :title="`${row.enrolledUniv} 등록`">🏆</span>
                  </span>
                  <span class="matrix-student-th-badges">
                    <span :class="['type-badge', getStudentTrack(row) === '학사' ? 'bac' : 'gen']">
                      {{ getStudentTrack(row) }}
                    </span>
                    <span :class="['dept-badge', getDeptBadgeClass(row.department)]">
                      {{ getDeptLabel(row.department, '-') }}
                    </span>
                  </span>
                </div>
              </th>
            </tr>
          </thead>
          <thead v-else>
            <tr>
              <th class="matrix-sticky-col matrix-col-header">
                학생명
              </th>
              <th class="matrix-sticky-type matrix-col-header">
                구분
              </th>
              <th class="matrix-sticky-dept matrix-col-header">
                계열
              </th>
              <th
                v-for="col in matrixUnivColumns"
                :key="col.univ"
                :class="['matrix-col-header', 'matrix-univ-th', { 'is-univ-focused': focusedUniv === col.univ }]"
              >
                <div class="matrix-univ-head-wrap">
                <label
                  :class="['matrix-univ-pick', { 'is-picked': isUnivPicked(col.univ) }]"
                  :title="isUnivPicked(col.univ) ? `${col.univ} 선택 해제` : `${col.univ}만 골라보기 (여러 학교 선택 가능)`"
                  @click.stop
                >
                  <input
                    type="checkbox"
                    :checked="isUnivPicked(col.univ)"
                    @change="togglePickedUniv(col.univ)"
                  />
                </label>
                <button
                  type="button"
                  class="matrix-univ-header-btn"
                  @click="toggleMatrixUnivFocus(col.univ)"
                  :title="`${col.univ} — 클릭하여 미입력(-) 학생만 보기/해제 (미입력 ${col.missingCount}명)`"
                >
                  <span class="matrix-univ-name">{{ col.univ }}</span>
                  <span class="matrix-univ-meta-row">
                    <span :class="['matrix-univ-missing-pill', { 'is-done': col.missingCount === 0, 'is-active': focusedUniv === col.univ }]">
                      {{ col.missingCount > 0 ? `미입력 ${col.missingCount}` : '확인완료' }}
                    </span>
                  </span>
                </button>
                </div>
              </th>
            </tr>
          </thead>
          <tbody>
            <tr v-if="matrixStudentRows.length === 0">
              <td :colspan="matrixTransposed ? 1 : 3 + matrixUnivColumns.length" class="empty-state">
                <Inbox :size="32" :stroke-width="1.5" />
                <p v-if="focusedUniv">
                  <strong>{{ focusedUniv }}</strong>에 미입력(-) 학생이 없습니다. (모든 학생 지원 또는 지원안함 완료)
                </p>
                <p v-else>일치하는 지원 학생 및 결과가 없습니다.</p>
                <button
                  v-if="focusedUniv || onlyZeroApps"
                  type="button"
                  class="matrix-empty-reset-btn"
                  @click="clearMatrixFocus"
                >
                  전체 학생 다시 보기
                </button>
              </td>
            </tr>

            <tr
              v-for="outer in matrixOuterItems"
              :key="matrixTransposed ? `u:${outer.univ}` : `s:${outer.student_name}`"
              :class="['matrix-row', matrixTransposed ? 'matrix-row-univ' : { 'row-has-enrolled': outer.hasEnrolled, 'row-no-apps': !outer.hasApps }]"
            >
              <!-- 전치 모드: 고정 열 = 대학명 -->
              <td
                v-if="matrixTransposed"
                :class="['matrix-sticky-univ', { 'is-univ-focused': focusedUniv === outer.univ }]"
              >
                <div class="matrix-univ-head-wrap">
                <label
                  :class="['matrix-univ-pick', { 'is-picked': isUnivPicked(outer.univ) }]"
                  :title="isUnivPicked(outer.univ) ? `${outer.univ} 선택 해제` : `${outer.univ}만 골라보기 (여러 학교 선택 가능)`"
                  @click.stop
                >
                  <input
                    type="checkbox"
                    :checked="isUnivPicked(outer.univ)"
                    @change="togglePickedUniv(outer.univ)"
                  />
                </label>
                <button
                  type="button"
                  class="matrix-univ-header-btn"
                  @click="toggleMatrixUnivFocus(outer.univ)"
                  :title="`${outer.univ} — 클릭하여 미입력(-) 학생만 보기/해제 (미입력 ${outer.missingCount}명)`"
                >
                  <span class="matrix-univ-name">{{ outer.univ }}</span>
                  <span :class="['matrix-univ-missing-pill', { 'is-done': outer.missingCount === 0, 'is-active': focusedUniv === outer.univ }]">
                    {{ outer.missingCount > 0 ? `미입력 ${outer.missingCount}` : '확인완료' }}
                  </span>
                </button>
                </div>
              </td>

              <template v-else v-for="row in [outer]" :key="row.student_name">
              <!-- 1) 고정 열: 학생명 (클릭 시 해당 학생의 학생별 지원 현황 페이지로 이동) -->
              <td class="matrix-sticky-col cell-student-name">
                <div class="matrix-student-info">
                  <button
                    type="button"
                    class="student-name-link"
                    :title="`${row.student_name} 학생별 지원 현황 페이지로 이동`"
                    @click.stop="$emit('select-student', row.student_name)"
                  >
                    {{ row.student_name }}
                  </button>
                  <span v-if="row.enrolledUniv" class="enrolled-indicator" :title="`${row.enrolledUniv} 등록`">🏆</span>
                </div>
              </td>

              <!-- 2) 고정 열: 구분 (학사 / 일반) -->
              <td class="matrix-sticky-type" style="text-align: center;">
                <span
                  :class="['type-badge', getStudentTrack(row) === '학사' ? 'bac' : 'gen']"
                >
                  {{ getStudentTrack(row) }}
                </span>
              </td>

              <!-- 3) 고정 열: 계열 (딱 맞는 너비) -->
              <td class="matrix-sticky-dept" style="text-align: center;">
                <span
                  :class="['dept-badge', getDeptBadgeClass(row.department)]"
                >
                  {{ getDeptLabel(row.department, '-') }}
                </span>
              </td>
              </template>

              <!-- 3) 매트릭스 셀 (일반: 가로 대학 / 전치: 가로 학생) -->
              <td
                v-for="{ row, col } in getMatrixCellPairs(outer)"
                :key="matrixTransposed ? row.student_name : col.univ"
                :class="['matrix-cell', {
                  'cell-univ-focused': focusedUniv === col.univ,
                  'cell-applied': !!row.appsByUniv[col.univ],
                  'cell-not-applied': !row.appsByUniv[col.univ] && row.notAppliedUnivSet.has(col.univ),
                  'cell-empty-add': !row.appsByUniv[col.univ] && !row.notAppliedUnivSet.has(col.univ),
                  'cell-editing': majorEditor.open && majorEditor.studentName === row.student_name && majorEditor.univ === col.univ,
                  'cell-enrolled': row.appsByUniv[col.univ] && row.appsByUniv[col.univ].is_enrolled,
                  'cell-stage1-pass': row.appsByUniv[col.univ] && unifiedStatusMap.get(row.appsByUniv[col.univ].id) === '1차합',
                  'cell-final-pass': row.appsByUniv[col.univ] && (unifiedStatusMap.get(row.appsByUniv[col.univ].id) === '최초합' || unifiedStatusMap.get(row.appsByUniv[col.univ].id) === '추가합'),
                  'cell-reserve': row.appsByUniv[col.univ] && unifiedStatusMap.get(row.appsByUniv[col.univ].id) === '예비'
                }]"
              >
                <!-- 지원한 학교인 경우: 단일 원클릭 토글 (대기->최초합->1차합->예비->불합) + 바로 옆 예비번호 -->
                <div v-if="row.appsByUniv[col.univ]" class="matrix-cell-content">
                  <div class="matrix-cell-row">
                    <!-- 원클릭 순환 토글 버튼 -->
                    <button
                      class="matrix-status-btn"
                      :data-status="unifiedStatusMap.get(row.appsByUniv[col.univ].id) || getUnifiedStatus(row.appsByUniv[col.univ])"
                      @click="cycleUnifiedStatus(row.appsByUniv[col.univ])"
                      title="클릭하여 결과 변경: 대기 ➔ 최초합 ➔ 1차합 ➔ 예비 ➔ 불합"
                    >
                      {{ unifiedStatusMap.get(row.appsByUniv[col.univ].id) || getUnifiedStatus(row.appsByUniv[col.univ]) }}
                    </button>

                    <!-- 옆에 붙은 예비번호 입력창 (화살표 제거) -->
                    <div class="matrix-waitlist-box">
                      <input
                        type="number"
                        min="1"
                        max="999"
                        v-model.number="row.appsByUniv[col.univ].waitlist_no"
                        @focus="rememberAppState(row.appsByUniv[col.univ])"
                        @input="onWaitlistInput(row.appsByUniv[col.univ], $event)"
                        @change="onWaitlistChange(row.appsByUniv[col.univ], $event)"
                        @keyup.enter="$event.target.blur()"
                        placeholder="예비"
                        class="matrix-waitlist-input no-spinner"
                      />
                      <span class="matrix-waitlist-unit">번</span>
                    </div>

                    <!-- 전형 칩 (기균/특성/농어촌): 고정 폭 슬롯이라 칩 유무와 상관없이 정렬 유지 -->
                    <span class="matrix-track-slot">
                      <span
                        v-if="shouldShowAppTrackChip(row.appsByUniv[col.univ], row)"
                        :class="['spe-chip', 'matrix-track-chip', getSpecialChipClass(row.appsByUniv[col.univ].apply_type)]"
                      >
                        {{ shortApplyType(row.appsByUniv[col.univ].apply_type) }}
                      </span>
                    </span>
                  </div>

                  <!-- 클릭하여 학과 / 전형 변경 -->
                  <button
                    type="button"
                    class="matrix-major-btn"
                    :title="`${row.appsByUniv[col.univ].major} (클릭하여 학과·전형 변경 또는 삭제)`"
                    @click.stop="openMajorEditor($event, { mode: 'edit', app: row.appsByUniv[col.univ], studentDepartment: row.department })"
                  >
                    <span class="matrix-major-label">{{ row.appsByUniv[col.univ].major }}</span>
                    <Pencil :size="10" :stroke-width="2" class="major-edit-icon" />
                  </button>
                </div>

                <!-- 지원안함으로 표시된 학교 -->
                <div v-else-if="row.notAppliedUnivSet.has(col.univ)" class="matrix-not-applied-box">
                  <button
                    type="button"
                    class="matrix-not-applied-pill"
                    :title="`${row.student_name} · ${col.univ} 지원안함 (클릭하여 해제)`"
                    @click.stop="toggleNotApplied(row.student_name, col.univ, false)"
                  >
                    <span class="not-applied-label">지원안함</span>
                    <span class="not-applied-undo-hint">해제</span>
                  </button>
                  <button
                    type="button"
                    class="matrix-not-applied-add-btn"
                    :title="`${row.student_name} - ${col.univ} 원서 추가`"
                    aria-label="원서 추가"
                    @click.stop="openMajorEditor($event, { mode: 'add', studentName: row.student_name, univ: col.univ, studentDepartment: row.department })"
                  >
                    <Plus :size="11" :stroke-width="2.4" />
                  </button>
                </div>

                <!-- 미입력 학교: + 추가 또는 X 지원안함 선택 -->
                <div v-else class="matrix-empty-cell">
                  <span class="matrix-empty-dash">-</span>
                  <div class="matrix-empty-actions">
                    <button
                      type="button"
                      class="matrix-quick-add-btn"
                      :title="`${row.student_name} - ${col.univ} 원서 추가`"
                      @click.stop="openMajorEditor($event, { mode: 'add', studentName: row.student_name, univ: col.univ, studentDepartment: row.department })"
                    >
                      <Plus :size="11" :stroke-width="2.4" />
                      <span>추가</span>
                    </button>
                    <button
                      type="button"
                      class="matrix-quick-skip-btn"
                      :title="`${row.student_name} · ${col.univ} 지원안함 표시`"
                      aria-label="지원안함"
                      @click.stop="toggleNotApplied(row.student_name, col.univ, true)"
                    >
                      <X :size="11" :stroke-width="2.5" />
                    </button>
                  </div>
                </div>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- 5. [모드 B] 학생별 지원 대학 묶어보기 뷰 -->
    <div v-else class="grouped-container">
      <div v-if="groupedStudents.length === 0" class="empty-state">
        <Inbox :size="36" :stroke-width="1.5" />
        <p>표시할 지원 학생이 없습니다.</p>
      </div>

      <div
        v-for="group in groupedStudents"
        :key="group.student_name"
        :data-grouped-student="group.student_name"
        :class="['student-card', { 'is-peer-highlighted': highlightedStudentName === group.student_name }]"
      >
        <div class="student-card-header" @click="toggleStudent(group.student_name)">
          <div class="student-profile">
            <div :class="['student-avatar', getStudentTrack(group) === '학사' ? 'bac' : 'gen']">
              <User :size="16" :stroke-width="2" />
            </div>
            <div>
              <div style="display: flex; align-items: center; gap: 8px; flex-wrap: wrap;">
                <button
                  type="button"
                  class="student-name-big-link"
                  :title="`${group.student_name} 학생별 지원 현황 페이지로 이동`"
                  @click.stop="$emit('select-student', group.student_name)"
                >
                  {{ group.student_name }}
                </button>
                <span
                  :class="['type-badge', getStudentTrack(group) === '학사' ? 'bac' : 'gen']"
                >
                  {{ getStudentTrack(group) }}
                </span>
                <span
                  :class="['dept-badge', getDeptBadgeClass(group.department)]"
                >
                  {{ getDeptLabel(group.department, '미기재') }}
                </span>
                <span v-if="group.enrolledUniv" class="mini-badge enrolled">
                  🏆 {{ group.enrolledUniv }} {{ group.enrolledMajor }} 최종진학
                </span>
              </div>
            </div>
          </div>

          <div class="student-status-summary">
            <span class="mini-badge total">총 {{ group.items.length }}곳 지원</span>
            <span v-if="group.stage1PassCount > 0" class="mini-badge pass">
              1차합 {{ group.stage1PassCount }}곳
            </span>
            <span v-if="group.finalPassCount > 0" class="mini-badge pass">
              합격 {{ group.finalPassCount }}곳
            </span>
            <ChevronDown
              :size="18"
              :style="{ transform: group.expanded ? 'rotate(180deg)' : 'rotate(0deg)', transition: 'transform 0.2s ease' }"
              color="#64748b"
            />
          </div>
        </div>

        <!-- 펼쳐진 카드 내부 학생별 지원 학교 리스트 (전략 열 제거) -->
        <div v-if="group.expanded" class="student-card-body">
          <table class="results-table compact-table">
            <thead>
              <tr>
                <th style="width: 160px;">지원 대학</th>
                <th>지원 학과 · 동일 지원자</th>
                <th style="width: 110px; text-align: center;">1차 전형</th>
                <th style="width: 130px; text-align: center;">최종 전형</th>
                <th style="width: 100px; text-align: center;">예비 번호</th>
                <th style="width: 100px; text-align: center;">최종 등록</th>
              </tr>
            </thead>
            <tbody>
              <tr
                v-for="app in group.items"
                :key="app.id"
                :class="{ 'row-enrolled': app.is_enrolled }"
              >
                <td><strong class="univ-text">{{ app.univ }}</strong></td>
                <td>
                  <div class="grouped-major-cell">
                    <button
                      type="button"
                      class="grouped-major-btn"
                      title="클릭하여 학과·전형 변경 또는 삭제"
                      @click.stop="openMajorEditor($event, { mode: 'edit', app, studentDepartment: group.department })"
                    >
                      <span class="major-text">{{ app.major }}</span>
                      <span v-if="shouldShowAppTrackChip(app, group)" :class="['spe-chip', getSpecialChipClass(app.apply_type)]">
                        {{ shortApplyType(app.apply_type) }}
                      </span>
                      <Pencil :size="11" :stroke-width="2" class="major-edit-icon" />
                    </button>

                    <div
                      v-if="(expandedPeerApplicantsMap.get(app.id) || emptyList).length > 0"
                      class="grouped-peer-row"
                    >
                      <span
                        class="grouped-peer-label"
                        :title="`동일 지원 ${(expandedPeerApplicantsMap.get(app.id) || emptyList).length}명`"
                        :aria-label="`동일 지원 ${(expandedPeerApplicantsMap.get(app.id) || emptyList).length}명`"
                      >
                        <Users :size="11" :stroke-width="2" />
                      </span>
                      <div class="grouped-peer-chips">
                        <button
                          v-for="peer in (expandedPeerApplicantsMap.get(app.id) || emptyList)"
                          :key="peer.id || peer.student_name"
                          type="button"
                          :class="['grouped-peer-chip', getPeerTrackClass(peer.effectiveTrack), { 'is-same-track': peer.effectiveTrack === getEffectiveApplyTrack(app, group), 'is-enrolled': peer.is_enrolled }]"
                          :title="getPeerChipTitle(peer)"
                          @click.stop="focusStudentCardInBoard(peer.student_name)"
                        >
                          <span class="grouped-peer-name">{{ peer.student_name }}</span>
                          <span class="grouped-peer-track">{{ peer.effectiveTrack }}</span>
                          <span
                            v-if="peer.resultBadge"
                            :class="['grouped-peer-status', `status-${peer.statusKey}`]"
                          >
                            {{ peer.resultBadge }}
                          </span>
                        </button>
                      </div>
                    </div>
                  </div>
                </td>

                <!-- 1차 결과 토글 -->
                <td style="text-align: center;">
                  <button
                    :class="['stage1-toggle-btn', app.stage1_result || '대기']"
                    @click="toggleStage1(app)"
                  >
                    {{ formatStage1(app.stage1_result) }}
                  </button>
                </td>

                <!-- 최종 결과 셀렉트 -->
                <td style="text-align: center;">
                  <select
                    v-model="app.final_result"
                    :class="['final-result-select', app.final_result || '대기']"
                    @focus="rememberAppState(app)"
                    @change="onFinalResultChange(app)"
                  >
                    <option value="대기">대기</option>
                    <option value="최초합">최초합</option>
                    <option value="예비">예비</option>
                    <option value="추가합">추가합</option>
                    <option value="불합격">불합격</option>
                  </select>
                </td>

                <!-- 예비번호 -->
                <td style="text-align: center;">
                  <div class="waitlist-wrap" v-if="app.final_result === '예비' || app.final_result === '추가합' || app.waitlist_no">
                    <input
                      type="number"
                      min="1"
                      max="999"
                      v-model.number="app.waitlist_no"
                      @focus="rememberAppState(app)"
                      @input="onWaitlistInput(app, $event)"
                      @change="onWaitlistChange(app, $event)"
                      @keyup.enter="$event.target.blur()"
                      placeholder="번호"
                      class="waitlist-input"
                    />
                    <span class="waitlist-unit">번</span>
                  </div>
                  <span v-else style="color: #cbd5e1;">-</span>
                </td>

                <!-- 최종 등록 토글 -->
                <td style="text-align: center;">
                  <button
                    :class="['enrolled-btn', { 'is-enrolled': app.is_enrolled }]"
                    @click="toggleEnrolled(app)"
                    :disabled="app.final_result === '불합격'"
                  >
                    {{ app.is_enrolled ? '등록완료 🏆' : '등록선택' }}
                  </button>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>

    <!-- 6. 학과·전형 빠른 변경 / 원서 추가 팝오버 -->
    <div
      v-if="majorEditor.open"
      ref="majorPopover"
      class="major-popover"
      :style="popoverStyle"
      @click.stop
    >
      <div class="major-popover-header">
        <div class="major-popover-title-wrap">
          <span class="major-popover-student">{{ majorEditor.studentName }}</span>
          <span class="major-popover-sep">·</span>
          <span class="major-popover-univ">{{ majorEditor.univ }}</span>
          <span
            v-if="majorEditor.studentDepartment && majorEditor.studentDepartment !== '미기재'"
            :class="['major-popover-dept-tag', getDeptBadgeClass(majorEditor.studentDepartment)]"
          >
            {{ majorEditor.studentDepartment }}
          </span>
        </div>
        <button type="button" class="major-popover-close" @click="closeMajorEditor" title="닫기 (ESC)">
          <X :size="14" :stroke-width="2.2" />
        </button>
      </div>

      <!-- 전형 구분 선택 바 -->
      <div class="major-popover-types">
        <span class="major-popover-type-label">전형</span>
        <div class="major-popover-type-chips">
          <button
            v-for="t in applyTypeOptions"
            :key="t"
            type="button"
            :class="['major-type-chip', { active: majorEditor.selectedApplyType === t }]"
            @click="onSelectApplyTypeInEditor(t)"
          >
            {{ t }}
          </button>
        </div>
      </div>

      <!-- 학과 검색창 + 계열 필터 -->
      <div class="major-popover-search-row">
        <div class="major-popover-search-box">
          <Search :size="13" :stroke-width="2" color="#64748b" />
          <input
            ref="majorSearchInput"
            v-model="majorEditor.search"
            type="text"
            placeholder="학과명 검색 (예: 기계, 경영, 컴퓨터)..."
            @keydown.esc.stop="closeMajorEditor"
          />
          <button
            v-if="majorEditor.search"
            type="button"
            class="major-search-clear"
            @click="majorEditor.search = ''"
          >
            <X :size="12" :stroke-width="2" />
          </button>
        </div>
        <div class="major-popover-dept-pills">
          <button
            v-for="df in ['ALL', '자연', '인문']"
            :key="df"
            type="button"
            :class="['major-dept-filter-btn', { active: majorEditor.deptFilter === df }]"
            @click="majorEditor.deptFilter = df"
          >
            {{ df === 'ALL' ? '전체' : df }}
          </button>
        </div>
      </div>

      <!-- 학과 목록 -->
      <div class="major-popover-list">
        <div v-if="majorEditor.loading" class="major-popover-empty">
          학과 목록을 불러오는 중입니다...
        </div>
        <div v-else-if="editorFilteredMajors.length === 0" class="major-popover-empty">
          <p>일치하는 모집 학과가 없습니다.</p>
          <button
            v-if="!majorEditor.showClosed && editorClosedCount > 0"
            type="button"
            class="major-show-closed-link"
            @click="majorEditor.showClosed = true"
          >
            미모집(0명) 학과 {{ editorClosedCount }}개 포함해서 보기
          </button>
        </div>
        <button
          v-else
          v-for="item in editorFilteredMajors"
          :key="item.id"
          type="button"
          :class="['major-option-item', {
            'is-current': majorEditor.mode === 'edit' && majorEditor.app && majorEditor.app.major === item.major,
            'is-closed': item.is_closed
          }]"
          :disabled="majorEditor.saving"
          @click="selectMajorOption(item)"
        >
          <div class="major-option-left">
            <Check
              v-if="majorEditor.mode === 'edit' && majorEditor.app && majorEditor.app.major === item.major"
              :size="13"
              :stroke-width="2.5"
              class="major-option-check"
            />
            <span class="major-option-name">{{ item.major }}</span>
            <span v-if="item.is_closed" class="major-closed-tag">미모집</span>
          </div>
          <div class="major-option-right">
            <span :class="['major-option-dept', getDeptShortClass(item.dept)]">
              {{ item.dept }}
            </span>
            <span :class="['major-option-quota', { 'zero-warn': isSelectedTrackZero(item) }]">
              {{ formatQuotaSummary(item) }}
            </span>
          </div>
        </button>
      </div>

      <!-- 하단 푸터: 미모집 포함 토글 + 삭제 / 지원안함 -->
      <div class="major-popover-footer">
        <div class="major-footer-toggles">
          <label class="major-closed-toggle">
            <input type="checkbox" v-model="majorEditor.showClosed" />
            <span>미모집(0명) 포함</span>
          </label>
          <label v-if="majorEditor.selectedApplyType === '특성화' || majorEditor.selectedApplyType === '기회균형'" class="major-closed-toggle">
            <input type="checkbox" v-model="majorEditor.trackOnly" />
            <span>{{ majorEditor.selectedApplyType }} 모집 학과만</span>
          </label>
        </div>

        <div v-if="majorEditor.mode === 'add'" class="major-popover-delete-wrap">
          <button
            type="button"
            class="major-skip-btn"
            :disabled="majorEditor.saving"
            @click="markNotAppliedFromEditor"
          >
            <X :size="12" :stroke-width="2.4" />
            <span>지원안함</span>
          </button>
        </div>

        <div v-else-if="majorEditor.mode === 'edit' && majorEditor.app" class="major-popover-delete-wrap">
          <button
            v-if="!majorEditor.confirmDelete"
            type="button"
            class="major-delete-btn"
            :disabled="majorEditor.saving"
            @click="majorEditor.confirmDelete = true"
          >
            <Trash2 :size="12" :stroke-width="2" />
            <span>원서 삭제</span>
          </button>
          <div v-else class="major-delete-confirm-group">
            <button
              type="button"
              class="major-delete-confirm-btn"
              :disabled="majorEditor.saving"
              @click="deleteCurrentApplication"
            >
              삭제 확인
            </button>
            <button
              type="button"
              class="major-delete-cancel-btn"
              @click="majorEditor.confirmDelete = false"
            >
              취소
            </button>
          </div>
        </div>
      </div>
    </div>

    <!-- 7. 저장 알림 토스트 -->
    <div v-if="toast.show" class="board-toast">
      {{ toast.message }}
    </div>
  </div>
</template>

<script>
import axios from 'axios';
import {
  Table,
  Users,
  RotateCw,
  Search,
  Inbox,
  User,
  ChevronDown,
  Pencil,
  Plus,
  School,
  Check,
  Trash2,
  X,
  Copy,
  ArrowLeftRight
} from 'lucide-vue-next';
import '../styles/AdmissionResultsBoard.css';
import WeeklyDeadlineCalendar from './WeeklyDeadlineCalendar.vue';
import {
  resolveStudentSpecProfile,
  evaluateSpecializedEligibility
} from '../utils/specializedCriteria';

const API_BASE_URL = (typeof window !== 'undefined' && (window.location.hostname === 'localhost' || window.location.hostname === '127.0.0.1'))
  ? 'http://127.0.0.1:8000'
  : 'https://peer-score-finder.onrender.com';

// 대학 서열 (위 → 아래). 분교/지방캠퍼스는 본교보다 먼저 판별해야 하므로 campus 규칙을 앞에 둔다.
const UNIV_TIERS = [
  { label: '서성한', patterns: ['서강', '성균관', '한양'] },
  { label: '중경외시 · 이화', patterns: ['중앙', '경희', '한국외', '외국어', '시립', '이화'] },
  { label: '건동홍 · 숙명', patterns: ['건국', '동국', '홍익', '숙명'] },
  { label: '국숭세단', patterns: ['국민', '숭실', '세종', '단국'] },
  { label: '광명상가', patterns: ['광운', '명지', '상명', '가톨릭'] },
  { label: '인아 · 수도권', patterns: ['인하', '아주', '항공', '인천', '가천', '경기', '서울여', '동덕', '덕성', '한성', '삼육', '서경', '한국공학', 'ERICA'] },
  { label: '지방캠퍼스', patterns: ['(세종)', '(천안)', '(글로컬)', '(원주)', '(국제)', '(WISE)'] }
];
const UNIV_CAMPUS_OVERRIDES = [
  { pattern: 'ERICA', tier: 5 },
  { pattern: '(세종)', tier: 6 },
  { pattern: '(천안)', tier: 6 },
  { pattern: '(글로컬)', tier: 6 },
  { pattern: '(원주)', tier: 6 },
  { pattern: '(국제)', tier: 6 },
  { pattern: '(WISE)', tier: 6 }
];

function getUnivTierInfo(name) {
  const s = String(name || '');
  const override = UNIV_CAMPUS_OVERRIDES.find(o => s.includes(o.pattern));
  const tiers = override ? [override.tier] : UNIV_TIERS.map((_, i) => i);
  for (const t of tiers) {
    const pats = UNIV_TIERS[t].patterns;
    // 세종대학교 vs 홍익대학교(세종) 같은 혼동 방지: 캠퍼스 표기는 override로만 처리
    const idx = override
      ? Math.max(0, pats.findIndex(p => s.includes(p)))
      : pats.findIndex(p => !p.startsWith('(') && s.includes(p));
    if (idx >= 0) return { tier: t, label: UNIV_TIERS[t].label, order: t * 100 + idx };
  }
  return { tier: UNIV_TIERS.length, label: '기타', order: UNIV_TIERS.length * 100 };
}

function getUnivRank(name) {
  return getUnivTierInfo(name).order;
}

const HANYANG_NAT_MAJOR_RE = /(건축|건설|도시|자원|전자|컴퓨터|소프트웨어|전기|생체|바이오|신소재|화학공학|생명공학|유기나노|에너지|기계|원자력|산업공학|자동차|데이터사이언스|수학|물리|화학|생명과학|식품영양)/;
const EMPTY_SET = new Set();
const EMPTY_ARRAY = Object.freeze([]);

export default {
  name: 'AdmissionResultsBoard',
  emits: ['select-student'],
  components: {
    WeeklyDeadlineCalendar,
    Table,
    Users,
    RotateCw,
    Search,
    Inbox,
    User,
    ChevronDown,
    Pencil,
    Plus,
    School,
    Check,
    Trash2,
    X,
    Copy,
    ArrowLeftRight
  },
  data() {
    return {
      emptyList: EMPTY_ARRAY,
      loading: false,
      viewMode: 'table', // 'table' (기본값) | 'grouped'
      searchKeyword: '',
      focusedStudentName: '',
      focusedUniv: '',
      onlyZeroApps: false,
      pickedUnivs: [], // 학교 골라보기: 체크한 학교만 매트릭스에 표시 (비어 있으면 전체)
      showUnivPicker: false,
      matrixTransposed: false, // true: 가로 학생 / 세로 대학
      filterTrack: 'ALL',
      filterDept: 'ALL',
      filterStage1: 'ALL',
      filterFinal: 'ALL',
      toeicCollapsed: true,
      specCollapsed: true,
      oppCollapsed: true,
      selectedOppStudentName: '',
      oppUnivFilter: 'ALL', // 'ALL' | 'APPLIED'
      toeicFilter: 'ALL', // 'ALL' | 'PRIMARY' | 'SECONDARY' | 'UNAPPLIED'
      toeicSort: 'SCORE', // 'SCORE' | 'STATUS'
      selectedSpecStudentName: '',
      specUnivFilter: 'MATCH', // 'ALL' | 'APPLIED' | 'MATCH' (기본: 지원가능 학과만)
      students: [],
      applications: [],
      notAppliedList: [],
      specializedCatalog: [],
      opportunityCatalog: [],
      expandedStudents: {},
      highlightedStudentName: '',
      highlightTimer: null,
      univMajorsCache: {},
      applyTypeOptions: ['학사', '일반', '특성화', '농어촌', '기회균형'],
      majorEditor: {
        open: false,
        mode: 'edit', // 'edit' | 'add'
        app: null,
        studentName: '',
        univ: '',
        studentDepartment: '',
        selectedApplyType: '학사',
        search: '',
        deptFilter: 'ALL',
        showClosed: false,
        trackOnly: false,
        loading: false,
        saving: false,
        confirmDelete: false,
        majors: [],
        top: 0,
        left: 0
      },
      toast: {
        show: false,
        message: '',
        timer: null
      }
    };
  },
  created() {
    this._lastInnerWidth = typeof window !== 'undefined' ? window.innerWidth : 0;
    this._majorEditorReqSeq = 0;
    this._pendingPrevState = new Map();
  },
  watch: {
    activeSpecStudent(newSt) {
      if (this.specUnivFilter === 'MATCH' && !(newSt && newSt.specProfile)) {
        this.specUnivFilter = 'ALL';
      }
    }
  },
  computed: {
    // 캘린더 "지원 N" 표시용: 대학별 지원 학생 수 (중복 학생 제외)
    appliedCountByUniv() {
      const studentsByUniv = {};
      for (const app of this.applications || []) {
        if (!app || !app.univ || !app.student_name) continue;
        if (!studentsByUniv[app.univ]) studentsByUniv[app.univ] = new Set();
        studentsByUniv[app.univ].add(app.student_name);
      }
      const counts = {};
      for (const [univ, set] of Object.entries(studentsByUniv)) counts[univ] = set.size;
      return counts;
    },
    popoverStyle() {
      return {
        top: `${this.majorEditor.top}px`,
        left: `${this.majorEditor.left}px`
      };
    },
    editorClosedCount() {
      return (this.majorEditor.majors || []).filter(m => m.is_closed).length;
    },
    editorFilteredMajors() {
      let list = this.majorEditor.majors || [];
      if (!this.majorEditor.showClosed) {
        list = list.filter(m => !m.is_closed);
      }
      const selType = this.majorEditor.selectedApplyType;
      if (this.majorEditor.trackOnly && (selType === '특성화' || selType === '기회균형')) {
        list = list.filter(m => !this.isSelectedTrackZero(m));
      }
      if (this.majorEditor.deptFilter !== 'ALL') {
        list = list.filter(m => (m.dept || '').includes(this.majorEditor.deptFilter));
      }
      const kw = (this.majorEditor.search || '').trim().toLowerCase();
      if (kw) {
        const isKau = (this.majorEditor.univ || '').includes('항공');
        const kauSubMap = isKau ? {
          '공과대학': '우주공학전공 항공공학전공 기계공학전공 항공mro전공 우주항공 신소재전공 반도체 신소재전공',
          'AI융합대학': '인공지능전공 컴퓨터공학전공 반도체시스템전공 전자 및 항공전자전공 ai융합 ict전공',
          '항공·경영대학': '항공교통전공 물류전공 경영전공 항공경영전공'
        } : {};
        list = list.filter(m =>
          (m.major && m.major.toLowerCase().includes(kw)) ||
          (m.college && m.college.toLowerCase().includes(kw)) ||
          (isKau && kauSubMap[m.major] && kauSubMap[m.major].includes(kw))
        );
      }
      return list;
    },
    filteredApplications() {
      let list = this.applications;

      if (this.focusedStudentName) {
        list = list.filter(a => a.student_name === this.focusedStudentName);
      }

      // 1) 검색어 필터 (학생명, 대학, 학과)
      if (this.searchKeyword.trim()) {
        const kw = this.searchKeyword.trim().toLowerCase();
        list = list.filter(a =>
          (a.student_name && a.student_name.toLowerCase().includes(kw)) ||
          (a.univ && a.univ.toLowerCase().includes(kw)) ||
          (a.major && a.major.toLowerCase().includes(kw))
        );
      }

      // 2) 구분 필터 (학사 / 일반)
      if (this.filterTrack !== 'ALL') {
        list = list.filter(a => this.getStudentTrack(a) === this.filterTrack);
      }

      // 3) 계열 필터
      if (this.filterDept !== 'ALL') {
        list = list.filter(a => {
          if (!a.department) return false;
          return a.department.includes(this.filterDept);
        });
      }

      // 3) 1차 결과 필터
      if (this.filterStage1 !== 'ALL') {
        list = list.filter(a => (a.stage1_result || '대기') === this.filterStage1);
      }

      // 4) 최종 결과 필터
      if (this.filterFinal !== 'ALL') {
        if (this.filterFinal === 'ENROLLED') {
          list = list.filter(a => a.is_enrolled);
        } else {
          list = list.filter(a => (a.final_result || '대기') === this.filterFinal);
        }
      }

      return list;
    },
    groupedStudents() {
      const map = {};
      this.filteredApplications.forEach(app => {
        if (!map[app.student_name]) {
          map[app.student_name] = {
            student_name: app.student_name,
            department: app.department,
            student_track: app.student_track,
            expanded: this.expandedStudents[app.student_name] === true, // 🌟 기본값: 모두 접혀있게 설정
            items: [],
            enrolledUniv: '',
            enrolledMajor: '',
            stage1PassCount: 0,
            finalPassCount: 0
          };
        }
        map[app.student_name].items.push(app);
        if (app.is_enrolled) {
          map[app.student_name].enrolledUniv = app.univ;
          map[app.student_name].enrolledMajor = app.major;
        }
        if (app.stage1_result === '합격') {
          map[app.student_name].stage1PassCount++;
        }
        if (app.final_result === '최초합' || app.final_result === '추가합') {
          map[app.student_name].finalPassCount++;
        }
      });

      return Object.values(map);
    },

    studentAppsMap() {
      const map = new Map();
      (this.applications || []).forEach(app => {
        if (!app || !app.student_name) return;
        if (!map.has(app.student_name)) map.set(app.student_name, []);
        map.get(app.student_name).push(app);
      });
      return map;
    },

    peerApplicantsByDeptMap() {
      const map = new Map();
      (this.applications || []).forEach(app => {
        if (!app || !app.student_name || !app.univ || !app.major) return;
        const key = this.normalizePeerMatchKey(app.univ, app.major);
        if (!key) return;

        if (!map.has(key)) map.set(key, new Map());
        const studentMap = map.get(key);

        const unified = this.getUnifiedStatus(app);
        const waitlistNo = app.waitlist_no ? Number(app.waitlist_no) : null;
        let resultBadge = '';
        let statusKey = 'pending';
        let statusRank = 4;

        if (app.is_enrolled) {
          resultBadge = '등록';
          statusKey = 'enrolled';
          statusRank = 0;
        } else if (unified === '최초합') {
          resultBadge = '최초합';
          statusKey = 'pass-first';
          statusRank = 1;
        } else if (unified === '추가합') {
          resultBadge = '추가합';
          statusKey = 'pass-add';
          statusRank = 2;
        } else if (unified === '예비') {
          resultBadge = waitlistNo ? `예비${waitlistNo}` : '예비';
          statusKey = 'wait';
          statusRank = 3;
        } else if (unified === '1차합') {
          resultBadge = '1차합';
          statusKey = 'stage1';
          statusRank = 4;
        } else if (unified === '불합') {
          resultBadge = '불합';
          statusKey = 'fail';
          statusRank = 6;
        } else {
          statusRank = 5;
        }

        const effectiveTrack = String(app.apply_type || '').trim() || this.getStudentTrack(app);
        const entry = {
          id: app.id,
          student_name: app.student_name,
          effectiveTrack,
          status: unified,
          waitlist_no: waitlistNo,
          is_enrolled: Boolean(app.is_enrolled),
          resultBadge,
          statusKey,
          statusRank
        };

        const existing = studentMap.get(app.student_name);
        if (!existing || entry.statusRank < existing.statusRank) {
          studentMap.set(app.student_name, entry);
        }
      });

      const result = new Map();
      map.forEach((studentMap, key) => {
        const list = Array.from(studentMap.values()).sort((a, b) => {
          if (a.statusRank !== b.statusRank) return a.statusRank - b.statusRank;
          return a.student_name.localeCompare(b.student_name, 'ko');
        });
        result.set(key, list);
      });
      return result;
    },

    unifiedStatusMap() {
      const map = new Map();
      (this.applications || []).forEach(app => {
        if (!app || app.id == null) return;
        map.set(app.id, this.getUnifiedStatus(app));
      });
      return map;
    },

    expandedPeerApplicantsMap() {
      const map = new Map();
      if (this.viewMode !== 'grouped') return map;
      const peerByDept = this.peerApplicantsByDeptMap;
      (this.groupedStudents || []).forEach(group => {
        if (!group.expanded) return;
        (group.items || []).forEach(app => {
          if (!app || app.id == null || !app.univ || !app.major) return;
          const key = this.normalizePeerMatchKey(app.univ, app.major);
          if (!key) return;
          const list = peerByDept.get(key) || EMPTY_ARRAY;
          map.set(app.id, list.filter(p => p.student_name !== app.student_name));
        });
      });
      return map;
    },

    toeicSummaryRows() {
      const rows = [];
      (this.students || []).forEach(s => {
        if (!s || !s.student_name) return;
        const rawScore = String(s.toeic_score || '').trim();
        const rawMemo = String(s.memo || '').trim();
        const hasLangMemo = /(토익|teps|텝스|공인영어|toefl)/i.test(rawMemo);
        if (!rawScore && !hasLangMemo) return;

        const langMemoLines = rawMemo
          ? rawMemo
              .split(/\n+/)
              .map(l => l.trim())
              .filter(l => /(토익|teps|텝스|공인영어|toefl)/i.test(l))
          : [];

        const exactNumMatch = rawScore.match(/^\d{3,4}$/);
        const estNumMatch = !exactNumMatch && rawScore.match(/^(\d)x+$/i);
        const numericScore = exactNumMatch ? parseInt(rawScore, 10) : null;
        const sortScore = exactNumMatch
          ? parseInt(rawScore, 10)
          : (estNumMatch ? parseInt(estNumMatch[1], 10) * 100 + 50 : -1);

        let scoreTierClass = 'pending';
        if (numericScore !== null) {
          if (numericScore >= 800) scoreTierClass = 'high';
          else if (numericScore >= 600) scoreTierClass = 'mid';
          else scoreTierClass = 'low';
        } else if (estNumMatch) {
          scoreTierClass = 'est';
        }

        const studentApps = this.studentAppsMap.get(s.student_name) || [];
        const matchedApps = [];
        studentApps.forEach(app => {
          const info = this.getToeicMatchInfo(app);
          if (info) {
            matchedApps.push({
              id: app.id,
              shortUniv: this.shortenUnivName(app.univ),
              major: app.major,
              tier: info.tier,
              shortBadge: info.shortBadge
            });
          }
        });

        const hasPrimary = matchedApps.some(m => m.tier === 'primary');
        const hasSecondary = matchedApps.some(m => m.tier === 'secondary');
        const statusType = hasPrimary ? 'primary' : (hasSecondary ? 'secondary' : 'none');
        const statusLabel = hasPrimary ? '토익전형 O' : (hasSecondary ? '반영·최저 O' : '미지원');

        rows.push({
          student_name: s.student_name,
          department: s.department,
          track: this.getStudentTrack(s),
          deptLabel: this.getDeptLabel(s.department, '-'),
          displayScore: rawScore || '메모만',
          sortScore,
          scoreTierClass,
          langMemoLines,
          matchedApps,
          statusType,
          statusLabel
        });
      });
      return rows;
    },

    toeicCounts() {
      const list = this.toeicSummaryRows;
      let primary = 0;
      let secondary = 0;
      let none = 0;
      for (const r of list) {
        if (r.statusType === 'primary') primary++;
        else if (r.statusType === 'secondary') secondary++;
        else none++;
      }
      return {
        total: list.length,
        primary,
        secondary,
        none
      };
    },

    filteredToeicRows() {
      if (this.toeicCollapsed) return EMPTY_ARRAY;
      let list = [...this.toeicSummaryRows];
      if (this.toeicFilter === 'PRIMARY') {
        list = list.filter(r => r.statusType === 'primary');
      } else if (this.toeicFilter === 'SECONDARY') {
        list = list.filter(r => r.statusType === 'secondary');
      } else if (this.toeicFilter === 'UNAPPLIED') {
        list = list.filter(r => r.statusType === 'none');
      }

      const statusOrder = { primary: 0, secondary: 1, none: 2 };
      return list.sort((a, b) => {
        if (this.toeicSort === 'STATUS') {
          const sa = statusOrder[a.statusType] ?? 9;
          const sb = statusOrder[b.statusType] ?? 9;
          if (sa !== sb) return sa - sb;
        }
        if (a.sortScore !== b.sortScore) return b.sortScore - a.sortScore;
        return a.student_name.localeCompare(b.student_name, 'ko');
      });
    },

    specializedStudents() {
      const list = [];
      (this.students || []).forEach(s => {
        if (!s || !s.student_name) return;
        const memo = String(s.memo || '').trim();
        const apps = this.studentAppsMap.get(s.student_name) || [];
        const specApps = apps.filter(a => String(a.apply_type || '').trim() === '특성화');
        const hasSpecMemo = memo.includes('특성화');
        if (!hasSpecMemo && specApps.length === 0) return;

        const specMemoLines = memo
          ? memo.split(/\n+/).map(l => l.trim()).filter(l => l.includes('특성화'))
          : [];
        const specMemoLine = specMemoLines.join(' · ');
        const specProfile = resolveStudentSpecProfile(specMemoLine);

        const otherApps = apps.filter(a => String(a.apply_type || '').trim() !== '특성화');
        list.push({
          student_name: s.student_name,
          department: s.department,
          gpa_score: String(s.gpa_score || '').trim(),
          toeic_score: String(s.toeic_score || '').trim(),
          specMemoLine,
          specProfile,
          apps,
          specApps,
          otherApps
        });
      });

      return list.sort((a, b) => {
        if (b.specApps.length !== a.specApps.length) return b.specApps.length - a.specApps.length;
        return a.student_name.localeCompare(b.student_name, 'ko');
      });
    },

    specializedUnivCount() {
      const univSet = new Set();
      (this.specializedCatalog || []).forEach(r => {
        if (r && r.univ) univSet.add(r.univ);
      });
      return univSet.size;
    },

    activeSpecStudent() {
      const list = this.specializedStudents;
      if (!list || list.length === 0) return null;
      if (this.selectedSpecStudentName) {
        const found = list.find(s => s.student_name === this.selectedSpecStudentName);
        if (found) return found;
      }
      return list[0];
    },

    specializedUnivList() {
      if (this.specCollapsed) return EMPTY_ARRAY;
      const rows = this.specializedCatalog || [];
      const byUniv = new Map();
      rows.forEach(r => {
        if (!r || !r.univ) return;
        if (!byUniv.has(r.univ)) byUniv.set(r.univ, []);
        byUniv.get(r.univ).push(r);
      });

      const activeSt = this.activeSpecStudent;
      const specProfile = activeSt ? activeSt.specProfile : null;
      const activeAppByUniv = new Map();
      if (activeSt) {
        (activeSt.apps || []).forEach(a => {
          if (!a || !a.univ) return;
          if (!activeAppByUniv.has(a.univ) || a.apply_type === '특성화') {
            activeAppByUniv.set(a.univ, a);
          }
        });
      }

      const result = [];
      byUniv.forEach((uRows, univ) => {
        const units = [];
        const groupChildMajors = new Map();
        const directTrackGroups = new Set();

        uRows.forEach(r => {
          const spe = Number(r.specialized_quota || 0);
          const grpQuota = Number(r.specialized_group_quota || 0);
          const tg = String(r.track_group || '').trim();
          if (spe > 0 && tg) {
            directTrackGroups.add(tg);
          }
          if (spe === 0 && grpQuota > 0 && tg) {
            if (!groupChildMajors.has(tg)) groupChildMajors.set(tg, []);
            groupChildMajors.get(tg).push(r.major);
          }
        });

        let totalQuota = 0;
        const handledGroups = new Set();
        uRows.forEach(r => {
          const spe = Number(r.specialized_quota || 0);
          const grpQuota = Number(r.specialized_group_quota || 0);
          const tg = String(r.track_group || '').trim();

          if (spe > 0) {
            totalQuota += spe;
            const childList = tg && groupChildMajors.has(tg) ? groupChildMajors.get(tg) : [];
            const evalRes = evaluateSpecializedEligibility(specProfile, univ, r.major);
            const baseTitle = childList.length > 0
              ? `${r.major} (${spe}명): ${childList.join(', ')}`
              : `${r.major} (${spe}명)`;
            units.push({
              label: r.major,
              quota: `${spe}명`,
              detailTitle: `${baseTitle} — ${evalRes.reason}`,
              matchStatus: evalRes.status,
              badgeText: evalRes.badgeText,
              shortReason: evalRes.shortReason || '',
              members: [r.major, ...childList]
            });
          } else if (grpQuota > 0) {
            if (tg && directTrackGroups.has(tg)) return;
            const groupKey = tg || r.major;
            if (handledGroups.has(groupKey)) return;
            handledGroups.add(groupKey);
            totalQuota += grpQuota;
            const childList = tg && groupChildMajors.has(tg) ? groupChildMajors.get(tg) : [r.major];
            const unitLabel = tg ? `${tg}(통합)` : r.major;
            const evalRes = evaluateSpecializedEligibility(specProfile, univ, unitLabel);
            const baseTitle = `${groupKey} (${grpQuota}명): ${childList.join(', ')}`;
            units.push({
              label: unitLabel,
              quota: `${grpQuota}명`,
              detailTitle: `${baseTitle} — ${evalRes.reason}`,
              matchStatus: evalRes.status,
              badgeText: evalRes.badgeText,
              shortReason: evalRes.shortReason || '',
              members: childList
            });
          }
        });

        const app = activeAppByUniv.get(univ) || null;
        // 특성화로 지원한 학과는 볼드 처리 (기회균형과 동일)
        units.forEach(x => {
          x.isCurrent = !!(app && app.apply_type === '특성화' &&
            (x.label === app.major || (x.members || []).includes(app.major)));
        });
        let studentStatus = 'NONE';
        if (app) {
          studentStatus = app.apply_type === '특성화' ? 'SPEC_APPLIED' : 'OTHER_APPLIED';
        } else if (activeSt && this.isNotApplied(activeSt.student_name, univ)) {
          studentStatus = 'SKIPPED';
        }

        const hasEligibleMatch = units.some(
          u => u.matchStatus === 'ELIGIBLE' || u.matchStatus === 'CONDITIONAL'
        );
        const okUnits = units.filter(x => x.matchStatus === 'ELIGIBLE');
        const condUnits = units.filter(x => x.matchStatus === 'CONDITIONAL');
        const noUnits = units.filter(x => x.matchStatus === 'INELIGIBLE');
        result.push({
          univ,
          totalQuota,
          units,
          okUnits,
          condUnits,
          noUnits,
          noGroups: (() => {
            const m = new Map();
            noUnits.forEach(x => {
              const k = x.shortReason || '기준학과 불일치';
              if (!m.has(k)) m.set(k, []);
              m.get(k).push(x);
            });
            return Array.from(m, ([reason, items]) => ({ reason, items }));
          })(),
          studentApp: app,
          studentStatus,
          hasEligibleMatch
        });
      });

      return result.sort((a, b) => {
        const rA = getUnivRank(a.univ);
        const rB = getUnivRank(b.univ);
        if (rA !== rB) return rA - rB;
        return a.univ.localeCompare(b.univ, 'ko');
      });
    },

    // 🌟 기회균형 전형: 메모에 '기회균형/기균'이 있거나 기회균형 원서가 있는 학생
    opportunityStudents() {
      const list = [];
      const OPP_RE = /기회균형|기균/;
      (this.students || []).forEach(s => {
        if (!s || !s.student_name) return;
        const memo = String(s.memo || '').trim();
        const apps = this.studentAppsMap.get(s.student_name) || [];
        const oppApps = apps.filter(a => String(a.apply_type || '').trim() === '기회균형');
        if (!OPP_RE.test(memo) && oppApps.length === 0) return;

        const oppMemoLine = memo
          ? memo.split(/\n+/).map(l => l.trim()).filter(l => OPP_RE.test(l)).join(' · ')
          : '';
        list.push({
          student_name: s.student_name,
          department: s.department,
          gpa_score: String(s.gpa_score || '').trim(),
          toeic_score: String(s.toeic_score || '').trim(),
          oppMemoLine,
          apps,
          oppApps,
          otherApps: apps.filter(a => String(a.apply_type || '').trim() !== '기회균형')
        });
      });
      return list.sort((a, b) => {
        if (b.oppApps.length !== a.oppApps.length) return b.oppApps.length - a.oppApps.length;
        return a.student_name.localeCompare(b.student_name, 'ko');
      });
    },

    opportunityUnivCount() {
      const univSet = new Set();
      (this.opportunityCatalog || []).forEach(r => {
        if (r && r.univ) univSet.add(r.univ);
      });
      return univSet.size;
    },

    activeOppStudent() {
      const list = this.opportunityStudents;
      if (!list || list.length === 0) return null;
      if (this.selectedOppStudentName) {
        const found = list.find(s => s.student_name === this.selectedOppStudentName);
        if (found) return found;
      }
      return list[0];
    },

    opportunityUnivList() {
      if (this.oppCollapsed) return EMPTY_ARRAY;
      const byUniv = new Map();
      (this.opportunityCatalog || []).forEach(r => {
        if (!r || !r.univ) return;
        if (!byUniv.has(r.univ)) byUniv.set(r.univ, []);
        byUniv.get(r.univ).push(r);
      });

      const activeSt = this.activeOppStudent;
      const activeAppByUniv = new Map();
      if (activeSt) {
        (activeSt.apps || []).forEach(a => {
          if (!a || !a.univ) return;
          if (!activeAppByUniv.has(a.univ) || a.apply_type === '기회균형') {
            activeAppByUniv.set(a.univ, a);
          }
        });
      }

      const result = [];
      byUniv.forEach((uRows, univ) => {
        const app = activeAppByUniv.get(univ) || null;
        let totalQuota = 0;
        const units = uRows.map(r => {
          const q = Number(r.opportunity_quota || 0);
          totalQuota += q;
          return {
            label: r.major,
            quota: `${q}명`,
            isCurrent: !!(app && app.apply_type === '기회균형' && app.major === r.major)
          };
        });

        let studentStatus = 'NONE';
        if (app) {
          studentStatus = app.apply_type === '기회균형' ? 'OPP_APPLIED' : 'OTHER_APPLIED';
        } else if (activeSt && this.isNotApplied(activeSt.student_name, univ)) {
          studentStatus = 'SKIPPED';
        }
        result.push({ univ, totalQuota, units, studentApp: app, studentStatus });
      });

      return result.sort((a, b) => {
        const rA = getUnivRank(a.univ);
        const rB = getUnivRank(b.univ);
        if (rA !== rB) return rA - rB;
        return a.univ.localeCompare(b.univ, 'ko');
      });
    },

    filteredOpportunityUnivList() {
      let list = this.opportunityUnivList;
      if (this.oppUnivFilter === 'APPLIED') {
        list = list.filter(u => u.studentStatus === 'OPP_APPLIED' || u.studentStatus === 'OTHER_APPLIED');
      }
      return list;
    },

    filteredSpecializedUnivList() {
      let list = this.specializedUnivList;
      if (this.specUnivFilter === 'APPLIED') {
        list = list.filter(u => u.studentStatus === 'SPEC_APPLIED' || u.studentStatus === 'OTHER_APPLIED');
      } else if (this.specUnivFilter === 'MATCH' && this.activeSpecStudent && this.activeSpecStudent.specProfile) {
        list = list.filter(u => u.hasEligibleMatch || u.studentStatus === 'SPEC_APPLIED');
      }
      return list;
    },

    notAppliedByStudentMap() {
      const map = new Map();
      (this.notAppliedList || []).forEach(item => {
        if (item && item.student_name && item.univ) {
          if (!map.has(item.student_name)) map.set(item.student_name, new Set());
          map.get(item.student_name).add(item.univ);
        }
      });
      return map;
    },

    // 🌟 [매트릭스 빠른 표] 가로 열: 학생들이 실제 지원한 대학 목록 (선호 순위 순 정렬)
    matrixUnivHeaders() {
      const set = new Set();
      this.filteredApplications.forEach(a => {
        if (a.univ) set.add(a.univ);
      });
      if (this.filterStage1 === 'ALL' && this.filterFinal === 'ALL' && !this.searchKeyword.trim() && !this.focusedStudentName) {
        (this.notAppliedList || []).forEach(item => {
          if (item && item.univ) set.add(item.univ);
        });
      }
      if (set.size === 0 && this.applications.length > 0) {
        this.applications.forEach(a => {
          if (a.univ) set.add(a.univ);
        });
      }
      if (this.focusedUniv) {
        set.add(this.focusedUniv);
      }
      const univs = Array.from(set);

      return univs.sort((a, b) => {
        const rA = getUnivRank(a);
        const rB = getUnivRank(b);
        if (rA !== rB) return rA - rB;
        return a.localeCompare(b, 'ko');
      });
    },

    baseMatrixStudentRows() {
      const filteredAppMap = {};
      this.filteredApplications.forEach(app => {
        if (!filteredAppMap[app.student_name]) filteredAppMap[app.student_name] = [];
        filteredAppMap[app.student_name].push(app);
      });

      const kw = this.searchKeyword.trim().toLowerCase();
      const hasResultFilter = this.filterStage1 !== 'ALL' || this.filterFinal !== 'ALL';

      const baseStudents = new Map();
      (this.students || []).forEach(s => {
        if (s && s.student_name) baseStudents.set(s.student_name, s);
      });
      (this.applications || []).forEach(app => {
        if (app && app.student_name && !baseStudents.has(app.student_name)) {
          baseStudents.set(app.student_name, {
            student_name: app.student_name,
            department: app.department,
            student_track: app.student_track
          });
        }
      });

      const notAppliedByStudent = this.notAppliedByStudentMap;
      const rows = [];
      baseStudents.forEach((studentInfo, sName) => {
        if (this.focusedStudentName && sName !== this.focusedStudentName) return;

        const matchingApps = filteredAppMap[sName] || [];
        const allApps = this.studentAppsMap.get(sName) || [];

        if (hasResultFilter && matchingApps.length === 0) return;

        if (this.filterTrack !== 'ALL' && this.getStudentTrack(studentInfo) !== this.filterTrack) return;
        if (this.filterDept !== 'ALL') {
          if (!studentInfo.department || !studentInfo.department.includes(this.filterDept)) return;
        }

        if (kw) {
          const nameMatched = sName.toLowerCase().includes(kw);
          if (!nameMatched && matchingApps.length === 0) return;
        }

        const appliedUnivSet = new Set();
        allApps.forEach(app => {
          if (app && app.univ) appliedUnivSet.add(app.univ);
        });

        const row = {
          student_name: sName,
          department: studentInfo.department,
          student_track: studentInfo.student_track,
          appsByUniv: {},
          appliedUnivSet,
          notAppliedUnivSet: notAppliedByStudent.get(sName) || EMPTY_SET,
          totalAppsCount: allApps.length,
          hasApps: matchingApps.length > 0,
          hasEnrolled: false,
          enrolledUniv: ''
        };
        matchingApps.forEach(app => {
          row.appsByUniv[app.univ] = app;
          if (app.is_enrolled) {
            row.hasEnrolled = true;
            row.enrolledUniv = app.univ;
          }
        });
        rows.push(row);
      });

      return rows.sort((a, b) => a.student_name.localeCompare(b.student_name, 'ko'));
    },

    zeroAppsStudentCount() {
      let count = 0;
      for (const r of this.baseMatrixStudentRows) {
        if (r.totalAppsCount === 0) count++;
      }
      return count;
    },

    matrixZeroFilteredRows() {
      if (!this.onlyZeroApps) return this.baseMatrixStudentRows;
      return this.baseMatrixStudentRows.filter(r => r.totalAppsCount === 0);
    },

    matrixUnivMissingCountMap() {
      const counts = new Map();
      const rows = this.matrixZeroFilteredRows;
      this.matrixUnivHeaders.forEach(univ => {
        let missing = 0;
        for (const r of rows) {
          if (!r.appliedUnivSet.has(univ) && !r.notAppliedUnivSet.has(univ)) {
            missing++;
          }
        }
        counts.set(univ, missing);
      });
      return counts;
    },

    // 필터 결과 전체 대학 열 (학교 골라보기 적용 전)
    matrixAllUnivColumns() {
      const countMap = this.matrixUnivMissingCountMap;
      return this.matrixUnivHeaders.map(univ => ({
        univ,
        missingCount: countMap.get(univ) ?? 0
      }));
    },

    pickedUnivSet() {
      return new Set(this.pickedUnivs);
    },

    // 실제 표에 그리는 대학 열: 체크한 학교가 있으면 그 학교들만
    matrixUnivColumns() {
      const all = this.matrixAllUnivColumns;
      if (this.pickedUnivs.length === 0) return all;
      const picked = this.pickedUnivSet;
      return all.filter(col => picked.has(col.univ) || col.univ === this.focusedUniv);
    },

    pickedVisibleCount() {
      return this.matrixUnivColumns.length;
    },

    // 🌟 [매트릭스 빠른 표] 세로 행: 듀이카 전체 학생 기준 행 데이터 (지원 학과가 없어도 모두 표시)
    matrixStudentRows() {
      const rows = this.matrixZeroFilteredRows;
      const u = this.focusedUniv;
      if (!u) return rows;

      return rows.filter(
        r => !r.appliedUnivSet.has(u) && !r.notAppliedUnivSet.has(u)
      );
    },

    // 매트릭스 표의 세로 행 목록 (일반: 학생 / 전치: 대학)
    matrixOuterItems() {
      if (!this.matrixTransposed) return this.matrixStudentRows;
      return this.matrixStudentRows.length > 0 ? this.matrixUnivColumns : [];
    }
  },
  mounted() {
    try {
      this.matrixTransposed = window.localStorage.getItem('resultsBoard.matrixTransposed') === '1';
      const savedPicked = JSON.parse(window.localStorage.getItem('resultsBoard.pickedUnivs') || '[]');
      if (Array.isArray(savedPicked)) this.pickedUnivs = savedPicked.filter(u => typeof u === 'string');
    } catch (e) { /* storage unavailable */ }
    this.loadData();
    this._lastInnerWidth = window.innerWidth;
    window.addEventListener('mousedown', this.handleOutsideClick);
    window.addEventListener('keydown', this.handleKeydown);
    window.addEventListener('resize', this.handleWindowResize);
  },
  activated() {
    if (this._hasActivatedOnce) {
      this.loadData({ quiet: true });
    }
    this._hasActivatedOnce = true;
  },
  beforeUnmount() {
    window.removeEventListener('mousedown', this.handleOutsideClick);
    window.removeEventListener('keydown', this.handleKeydown);
    window.removeEventListener('resize', this.handleWindowResize);
    if (this.toast.timer) clearTimeout(this.toast.timer);
    if (this.highlightTimer) clearTimeout(this.highlightTimer);
  },
  methods: {
    getStudentTrack(row) {
      if (row && row.student_track && (row.student_track === '학사' || row.student_track === '일반')) {
        return row.student_track;
      }
      const dept = String((row && row.department) || '');
      if (dept.includes('일반') && !dept.includes('학사')) return '일반';
      return '학사';
    },

    shouldShowAppTrackChip(app, studentRow) {
      if (!app || !app.apply_type) return false;
      const t = String(app.apply_type).trim();
      if (!t) return false;
      if (t !== '일반' && t !== '학사') return true;
      return t !== this.getStudentTrack(studentRow);
    },

    syncStudentRowTrackIfUniform(studentName) {
      if (!studentName) return;
      const studentApps = this.applications.filter(a => a.student_name === studentName);
      const regTypes = studentApps
        .map(a => String(a.apply_type || '').trim())
        .filter(t => t === '일반' || t === '학사');
      if (regTypes.length === 0) return;
      const first = regTypes[0];
      if (!regTypes.every(t => t === first)) return;
      studentApps.forEach(a => {
        const rawDept = String(a.department || '');
        const suffix = rawDept.includes('자연') ? '자연' : (rawDept.includes('인문') ? '인문' : '');
        a.student_track = first;
        a.department = `${first}${suffix}`;
      });
      const stEntry = (this.students || []).find(s => s.student_name === studentName);
      if (stEntry) {
        const rawDept = String(stEntry.department || '');
        const suffix = rawDept.includes('자연') ? '자연' : (rawDept.includes('인문') ? '인문' : '');
        stEntry.student_track = first;
        stEntry.department = `${first}${suffix}`;
      }
    },

    showToast(msg) {
      if (this.toast.timer) clearTimeout(this.toast.timer);
      this.toast.message = msg;
      this.toast.show = true;
      this.toast.timer = setTimeout(() => {
        this.toast.show = false;
      }, 2600);
    },

    handleOutsideClick(e) {
      if (!this.majorEditor.open) return;
      const pop = this.$refs.majorPopover;
      if (pop && !pop.contains(e.target)) {
        this.closeMajorEditor();
      }
    },

    handleKeydown(e) {
      if (e.key === 'Escape' && this.majorEditor.open) {
        this.closeMajorEditor();
      }
    },

    handleWindowResize() {
      const w = window.innerWidth;
      if (w !== this._lastInnerWidth) {
        this._lastInnerWidth = w;
        if (this.majorEditor.open) {
          this.closeMajorEditor();
        }
      }
    },

    async openMajorEditor(event, { mode, app = null, studentName = '', univ = '', studentDepartment = '', forceApplyType = '' }) {
      const reqSeq = ++this._majorEditorReqSeq;
      const targetEl = event?.currentTarget;
      const rect = targetEl ? targetEl.getBoundingClientRect() : { bottom: 160, top: 120, left: 200 };

      const popWidth = 340;
      const popHeight = 420;
      const vw = window.innerWidth;
      const vh = window.innerHeight;

      let left = rect.left;
      if (left + popWidth > vw - 12) {
        left = vw - popWidth - 12;
      }
      if (left < 12) left = 12;

      let top = rect.bottom + 6;
      if (top + popHeight > vh - 12 && rect.top - popHeight - 6 > 12) {
        top = rect.top - popHeight - 6;
      } else if (top + popHeight > vh - 12) {
        top = Math.max(12, vh - popHeight - 12);
      }

      const resolvedStudent = mode === 'edit' ? app.student_name : studentName;
      const resolvedUniv = mode === 'edit' ? app.univ : univ;
      const resolvedDept = studentDepartment || (app && app.department) || '';
      const defaultTrack = forceApplyType
        ? forceApplyType
        : ((mode === 'edit' && app.apply_type)
          ? app.apply_type
          : this.getStudentTrack({ department: resolvedDept, student_track: app && app.student_track }));

      this.majorEditor.open = true;
      this.majorEditor.mode = mode;
      this.majorEditor.app = app;
      this.majorEditor.studentName = resolvedStudent;
      this.majorEditor.univ = resolvedUniv;
      this.majorEditor.studentDepartment = resolvedDept;
      this.majorEditor.selectedApplyType = defaultTrack;
      this.majorEditor.search = '';
      this.majorEditor.deptFilter = 'ALL';
      this.majorEditor.showClosed = false;
      this.majorEditor.trackOnly = forceApplyType === '특성화' || forceApplyType === '기회균형';
      this.majorEditor.confirmDelete = false;
      this.majorEditor.saving = false;
      this.majorEditor.top = Math.round(top);
      this.majorEditor.left = Math.round(left);

      this.$nextTick(() => {
        if (reqSeq === this._majorEditorReqSeq && this.$refs.majorSearchInput) {
          this.$refs.majorSearchInput.focus();
        }
      });

      if (this.univMajorsCache[resolvedUniv]) {
        this.majorEditor.majors = this.univMajorsCache[resolvedUniv];
        this.majorEditor.loading = false;
        return;
      }

      this.majorEditor.majors = [];
      this.majorEditor.loading = true;
      try {
        const res = await axios.get(`${API_BASE_URL}/api/quota/univ-majors`, {
          params: { univ: resolvedUniv }
        });
        const list = Array.isArray(res.data) ? res.data : [];
        this.univMajorsCache[resolvedUniv] = list;
        if (reqSeq === this._majorEditorReqSeq && this.majorEditor.open && this.majorEditor.univ === resolvedUniv) {
          this.majorEditor.majors = list;
        }
      } catch (err) {
        if (reqSeq === this._majorEditorReqSeq) {
          console.error('대학 학과 목록 로드 실패:', err);
        }
      } finally {
        if (reqSeq === this._majorEditorReqSeq) {
          this.majorEditor.loading = false;
        }
      }
    },

    closeMajorEditor() {
      this._majorEditorReqSeq++;
      this.majorEditor.open = false;
      this.majorEditor.confirmDelete = false;
    },

    async onSelectApplyTypeInEditor(trackType) {
      this.majorEditor.selectedApplyType = trackType;
      if (this.majorEditor.mode === 'edit' && this.majorEditor.app && !this.majorEditor.saving) {
        const app = this.majorEditor.app;
        if (app.apply_type === trackType) return;
        const prev = app.apply_type;
        app.apply_type = trackType;
        try {
          await axios.patch(`${API_BASE_URL}/api/applications/${app.id}/result`, {
            apply_type: trackType
          });
          this.syncStudentRowTrackIfUniform(app.student_name);
          this.showToast(`${app.student_name} · ${app.univ} 전형 → ${trackType} 변경`);
        } catch (err) {
          app.apply_type = prev;
          console.error('전형 변경 실패:', err);
          alert('전형 변경에 실패했습니다.');
        }
      }
    },

    isSelectedTrackZero(item) {
      const t = this.majorEditor.selectedApplyType;
      if (t === '일반') return (item.gen || 0) === 0 && (item.general_group_quota || 0) === 0;
      if (t === '학사') return (item.bac || 0) === 0 && (item.bachelor_group_quota || 0) === 0;
      if (t === '특성화') return (item.spe || 0) === 0 && (item.specialized_group_quota || 0) === 0;
      if (t === '농어촌') return (item.rural || 0) === 0 && (item.rural_group_quota || 0) === 0;
      if (t === '기회균형') return (item.opp || 0) === 0;
      return false;
    },

    formatQuotaSummary(item) {
      const parts = [];
      if (item.bac > 0 && item.track_group && item.bachelor_group_quota > 0) {
        parts.push(`학 ${item.bac}+계${item.bachelor_group_quota}`);
      } else if (item.is_bachelor_group || (item.bachelor_group_quota > 0 && item.bac === 0)) {
        parts.push(item.track_group ? `계학 ${item.bachelor_group_quota}` : `통합학 ${item.bachelor_group_quota}`);
      } else {
        parts.push(`학 ${item.bac}`);
      }
      if (item.gen > 0 && item.track_group && item.general_group_quota > 0) {
        parts.push(`일 ${item.gen}+계${item.general_group_quota}`);
      } else if (item.is_general_group || (item.general_group_quota > 0 && item.gen === 0)) {
        parts.push(item.track_group ? `계일 ${item.general_group_quota}` : `통합일 ${item.general_group_quota}`);
      } else {
        parts.push(`일 ${item.gen}`);
      }
      if (item.spe > 0) parts.push(`특${item.spe}`);
      else if (item.specialized_group_quota > 0) parts.push(`계특${item.specialized_group_quota}`);
      if (item.rural > 0) parts.push(`농${item.rural}`);
      else if (item.rural_group_quota > 0) parts.push(`계농${item.rural_group_quota}`);
      if (item.opp > 0) parts.push(`기${item.opp}`);
      return parts.join('·');
    },

    async selectMajorOption(item) {
      if (this.majorEditor.saving) return;
      this.majorEditor.saving = true;

      const selectedType = this.majorEditor.selectedApplyType || '학사';
      try {
        if (this.majorEditor.mode === 'edit' && this.majorEditor.app) {
          const app = this.majorEditor.app;
          const prevMajor = app.major;
          const prevType = app.apply_type;

          app.major = item.major;
          app.apply_type = selectedType;

          try {
            await axios.patch(`${API_BASE_URL}/api/applications/${app.id}/result`, {
              major: item.major,
              apply_type: selectedType
            });
            this.syncStudentRowTrackIfUniform(app.student_name);
            this.showToast(`${app.student_name} · ${app.univ} → ${item.major} (${selectedType})`);
            this.closeMajorEditor();
          } catch (err) {
            app.major = prevMajor;
            app.apply_type = prevType;
            throw err;
          }
        } else if (this.majorEditor.mode === 'add') {
          const targetStudent = this.majorEditor.studentName;
          const targetUniv = this.majorEditor.univ;
          const res = await axios.post(`${API_BASE_URL}/api/applications`, {
            student_name: targetStudent,
            univ: targetUniv,
            major: item.major,
            memo: '적정',
            apply_type: selectedType
          });
          this.notAppliedList = (this.notAppliedList || []).filter(
            na => !(na.student_name === targetStudent && na.univ === targetUniv)
          );
          const created = res.data?.application;
          if (created) {
            const idx = this.applications.findIndex(a => a.id === created.id);
            if (idx >= 0) {
              this.applications.splice(idx, 1, created);
            } else {
              this.applications.push(created);
            }
          } else {
            await this.loadData();
          }
          this.showToast(`${targetStudent} · ${targetUniv} ${item.major} 추가됨`);
          this.closeMajorEditor();
        }
      } catch (err) {
        console.error('학과 저장 실패:', err);
        alert('학과 저장에 실패했습니다. 다시 시도해 주세요.');
      } finally {
        this.majorEditor.saving = false;
      }
    },

    isNotApplied(studentName, univ) {
      if (!studentName || !univ) return false;
      const set = this.notAppliedByStudentMap.get(studentName);
      return set ? set.has(univ) : false;
    },

    async toggleNotApplied(studentName, univ, nextState) {
      if (!studentName || !univ) return;
      const prevList = [...(this.notAppliedList || [])];
      if (nextState) {
        if (!this.isNotApplied(studentName, univ)) {
          this.notAppliedList = [...prevList, { student_name: studentName, univ }];
        }
      } else {
        this.notAppliedList = prevList.filter(
          na => !(na.student_name === studentName && na.univ === univ)
        );
      }
      try {
        await axios.post(`${API_BASE_URL}/api/applications/not-applied`, {
          student_name: studentName,
          univ,
          not_applied: Boolean(nextState)
        });
        this.showToast(`${studentName} · ${univ} ${nextState ? '지원안함 표시' : '지원안함 해제'}`);
      } catch (err) {
        this.notAppliedList = prevList;
        console.error('지원안함 저장 실패:', err);
        alert('지원안함 상태 저장에 실패했습니다. 다시 시도해 주세요.');
      }
    },

    async markNotAppliedFromEditor() {
      const targetStudent = this.majorEditor.studentName;
      const targetUniv = this.majorEditor.univ;
      if (!targetStudent || !targetUniv || this.majorEditor.saving) return;
      this.majorEditor.saving = true;
      try {
        await this.toggleNotApplied(targetStudent, targetUniv, true);
        this.closeMajorEditor();
      } finally {
        this.majorEditor.saving = false;
      }
    },

    async deleteCurrentApplication() {
      const app = this.majorEditor.app;
      if (!app || this.majorEditor.saving) return;
      this.majorEditor.saving = true;
      try {
        await axios.delete(`${API_BASE_URL}/api/applications/${app.id}`);
        this.applications = this.applications.filter(a => a.id !== app.id);
        this.showToast(`${app.student_name} · ${app.univ} (${app.major}) 삭제됨`);
        this.closeMajorEditor();
      } catch (err) {
        console.error('원서 삭제 실패:', err);
        alert('삭제에 실패했습니다. 다시 시도해 주세요.');
      } finally {
        this.majorEditor.saving = false;
      }
    },

    toggleStudent(name) {
      this.expandedStudents[name] = !this.expandedStudents[name];
    },

    normalizePeerMatchKey(univ, major) {
      const u = String(univ || '').trim().replace(/\s+/g, '');
      const m = String(major || '').trim().replace(/\s+/g, '');
      if (!u || !m) return '';
      return `${u}|||${m}`;
    },

    getEffectiveApplyTrack(app, studentRow) {
      const t = String((app && app.apply_type) || '').trim();
      if (t) return t;
      return this.getStudentTrack(studentRow || app);
    },

    getPeerChipTitle(peer) {
      if (!peer) return '';
      const statusText = peer.is_enrolled
        ? '등록완료'
        : (peer.resultBadge || '대기');
      return `${peer.student_name} (${peer.effectiveTrack}) · ${statusText} · 클릭 시 해당 학생 카드로 이동`;
    },

    focusStudentCardInBoard(studentName) {
      if (!studentName) return;
      if (this.focusedStudentName && this.focusedStudentName !== studentName) {
        this.focusedStudentName = '';
      }
      const isVisible = this.groupedStudents.some(g => g.student_name === studentName);
      if (!isVisible) {
        this.searchKeyword = '';
        this.filterTrack = 'ALL';
        this.filterDept = 'ALL';
        this.filterStage1 = 'ALL';
        this.filterFinal = 'ALL';
      }
      this.expandedStudents[studentName] = true;
      this.highlightedStudentName = studentName;
      if (this.highlightTimer) clearTimeout(this.highlightTimer);
      this.highlightTimer = setTimeout(() => {
        this.highlightedStudentName = '';
      }, 1600);

      this.$nextTick(() => {
        const cards = this.$el?.querySelectorAll?.('[data-grouped-student]');
        if (!cards) return;
        for (const el of cards) {
          if (el.getAttribute('data-grouped-student') === studentName) {
            el.scrollIntoView({ behavior: 'smooth', block: 'center' });
            break;
          }
        }
      });
    },

    toggleStudentFilter(name) {
      if (!name) return;
      if (this.focusedStudentName === name) {
        this.focusedStudentName = '';
      } else {
        this.focusedStudentName = name;
        this.searchKeyword = '';
      }
    },

    toggleMatrixUnivFocus(univ) {
      if (!univ) return;
      this.focusedUniv = this.focusedUniv === univ ? '' : univ;
    },

    toggleMatrixTransposed() {
      this.matrixTransposed = !this.matrixTransposed;
      try {
        window.localStorage.setItem('resultsBoard.matrixTransposed', this.matrixTransposed ? '1' : '0');
      } catch (e) { /* storage unavailable */ }
    },

    // 한 행에 들어갈 셀의 { row: 학생행, col: 대학열 } 쌍
    getMatrixCellPairs(outer) {
      if (this.matrixTransposed) {
        return this.matrixStudentRows.map(row => ({ row, col: outer }));
      }
      return this.matrixUnivColumns.map(col => ({ row: outer, col }));
    },

    isUnivPicked(univ) {
      return this.pickedUnivSet.has(univ);
    },

    togglePickedUniv(univ) {
      if (!univ) return;
      this.pickedUnivs = this.isUnivPicked(univ)
        ? this.pickedUnivs.filter(u => u !== univ)
        : [...this.pickedUnivs, univ].sort((a, b) => {
          const rA = getUnivRank(a);
          const rB = getUnivRank(b);
          return rA !== rB ? rA - rB : a.localeCompare(b, 'ko');
        });
      this.persistPickedUnivs();
    },

    clearPickedUnivs() {
      this.pickedUnivs = [];
      this.showUnivPicker = false;
      this.persistPickedUnivs();
    },

    persistPickedUnivs() {
      try {
        window.localStorage.setItem('resultsBoard.pickedUnivs', JSON.stringify(this.pickedUnivs));
      } catch (e) { /* storage unavailable */ }
    },

    clearMatrixFocus() {
      this.focusedUniv = '';
      this.onlyZeroApps = false;
    },

    async copyMissingStudents() {
      let names = [];
      let label = '';

      if (this.focusedUniv) {
        const u = this.focusedUniv;
        names = this.matrixZeroFilteredRows
          .filter(r => !r.appliedUnivSet.has(u) && !r.notAppliedUnivSet.has(u))
          .map(r => r.student_name);
        label = `${u} 미입력 학생`;
      } else if (this.onlyZeroApps) {
        names = this.matrixStudentRows.map(r => r.student_name);
        label = '원서 미등록(0곳) 학생';
      }

      if (names.length === 0) {
        this.showToast('복사할 학생 명단이 없습니다.');
        return;
      }

      const text = `${label} (${names.length}명)\n${names.join(', ')}`;
      try {
        if (navigator.clipboard && navigator.clipboard.writeText) {
          await navigator.clipboard.writeText(text);
        } else {
          const ta = document.createElement('textarea');
          ta.value = text;
          ta.style.position = 'fixed';
          ta.style.opacity = '0';
          document.body.appendChild(ta);
          ta.select();
          document.execCommand('copy');
          document.body.removeChild(ta);
        }
        this.showToast(`${label} ${names.length}명 명단 복사됨`);
      } catch (err) {
        console.error('클립보드 복사 실패:', err);
        alert('명단 복사에 실패했습니다.');
      }
    },

    shortenUnivName(univ) {
      const s = String(univ || '').trim();
      if (!s) return '';
      if (s === '서울시립대학교') return '시립대';
      if (s.startsWith('한국외국어대학교')) return s.replace('한국외국어대학교', '한국외대');
      return s
        .replace('여자대학교', '여대')
        .replace('대학교', '대');
    },

    getToeicMatchInfo(app) {
      if (!app || !app.univ) return null;
      const univ = String(app.univ).trim();
      const major = String(app.major || '').trim();

      if (univ.includes('서울시립')) {
        if (major.includes('음악')) return null;
        return { tier: 'primary', badge: '1단계 공인영어 100%', shortBadge: '공인영어' };
      }
      if (univ.includes('인천대')) {
        if (/(조형예술|스포츠과학|공연예술)/.test(major)) return null;
        return { tier: 'primary', badge: '공인영어60%+면접 (최저500↑)', shortBadge: '영어60%' };
      }
      if (univ === '상명대학교(서울)' || univ === '상명대학교') {
        return { tier: 'primary', badge: '공인영어 전형', shortBadge: '공인영어' };
      }
      if (univ === '한양대학교(ERICA)') {
        return { tier: 'primary', badge: '공인영어30% 필수', shortBadge: '영어30%' };
      }
      if (univ === '홍익대학교(세종)') {
        if (/(디자인컨버전스|영상·애니메이션|영상애니메이션|게임그래픽|산업스포츠)/.test(major)) return null;
        return { tier: 'primary', badge: '공인영어 필수', shortBadge: '공인영어' };
      }
      if (univ === '중앙대학교(다빈치)') {
        if (/(첨단소재|생명자원|식품공|식품영양|시스템생명|예술공|사진)/.test(major)) {
          return { tier: 'primary', badge: '공인영어 전형', shortBadge: '공인영어' };
        }
        return null;
      }
      if (univ === '단국대학교(천안)') {
        if (major.includes('보건행정')) {
          return { tier: 'primary', badge: '공인영어70%', shortBadge: '영어70%' };
        }
        return null;
      }
      if (univ.includes('경희대')) {
        if (/(전자공|반도체공|생체의공|산업디자인|시각디자인|환경조경디자인|의류디자인|디지털콘텐츠|연극영화|음악|체육|골프|태권도|스포츠지도)/.test(major)) {
          return { tier: 'primary', badge: '공인영어30~60%', shortBadge: '영어30~60%' };
        }
        return { tier: 'secondary', badge: '필답90%+공인영어10%', shortBadge: '10%반영' };
      }
      if (univ.includes('이화여대')) {
        if (/(약학|국제학)/.test(major)) {
          return { tier: 'primary', badge: '공인영어 필수', shortBadge: '공인영어' };
        }
        return null;
      }
      if (univ === '한양대학교(서울)') {
        if (HANYANG_NAT_MAJOR_RE.test(major) && !/(의류|정보시스템|실내건축디자인|간호)/.test(major)) {
          return { tier: 'secondary', badge: '자연 최저(토익600↑/TEPS250↑)', shortBadge: '자연최저' };
        }
        return null;
      }
      if (univ.includes('동덕여대')) {
        if (major.includes('약학')) {
          return { tier: 'secondary', badge: '공인영어10% 반영', shortBadge: '10%반영' };
        }
        return null;
      }
      if (univ.includes('삼육대')) {
        if (major.includes('약학')) {
          return { tier: 'secondary', badge: '1단계 공인영어 20%', shortBadge: '영어20%' };
        }
        return null;
      }
      return null;
    },

    async loadData({ quiet = false } = {}) {
      if (!quiet) {
        this.loading = true;
      }
      try {
        const res = await axios.get(`${API_BASE_URL}/api/applications/results-board`);
        if (res.data) {
          this.students = res.data.students || [];
          this.applications = res.data.applications || [];
          this.notAppliedList = res.data.not_applied || [];
          this.specializedCatalog = res.data.specialized_catalog || [];
          this.opportunityCatalog = res.data.opportunity_catalog || [];
        }
      } catch (err) {
        console.error('결과 현황판 로드 오류:', err);
      } finally {
        if (!quiet) {
          this.loading = false;
        }
      }
    },

    formatStage1(val) {
      if (!val || val === '대기') return '대기';
      if (val === '합격') return '1차합격';
      if (val === '불합격') return '1차불합';
      return val;
    },

    // 🌟 계열 배지 클래스/라벨 통일 헬퍼 (자연=teal / 인문=blue / 예체능=orange)
    getDeptBadgeClass(dept) {
      if (!dept) return 'unknown';
      if (dept.includes('자연')) return 'natural';
      if (dept.includes('인문')) return 'human';
      if (dept.includes('예체능')) return 'art';
      return 'unknown';
    },

    getDeptShortClass(dept) {
      if (!dept) return 'etc';
      if (dept.includes('자연')) return 'nat';
      if (dept.includes('인문')) return 'hum';
      if (dept.includes('예체능')) return 'art';
      return 'etc';
    },

    getDeptLabel(dept, fallback = '-') {
      if (!dept) return fallback;
      if (dept.includes('자연')) return '자연';
      if (dept.includes('인문')) return '인문';
      if (dept.includes('예체능')) return '예체능';
      return fallback;
    },

    // 🌟 원클릭 통합 상태 계산 (대기 / 최초합 / 추가합 / 1차합 / 예비 / 불합)
    getUnifiedStatus(app) {
      if (!app) return '대기';
      if (app.final_result === '최초합') return '최초합';
      if (app.final_result === '추가합') return '추가합';
      if (app.final_result === '예비') return '예비';
      if (app.stage1_result === '합격') return '1차합';
      if (app.final_result === '불합격' || app.stage1_result === '불합격') return '불합';
      return '대기';
    },

    rememberAppState(app) {
      if (!app || app.id == null) return;
      this._pendingPrevState.set(app.id, {
        stage1_result: app.stage1_result,
        final_result: app.final_result,
        waitlist_no: app.waitlist_no,
        is_enrolled: app.is_enrolled
      });
    },

    // 🌟 한 번 누를 때마다 순환: 대기 ➔ 최초합/추가합 ➔ 1차합 ➔ 예비 ➔ 불합 ➔ 대기
    async cycleUnifiedStatus(app) {
      const prev = {
        stage1_result: app.stage1_result,
        final_result: app.final_result,
        is_enrolled: app.is_enrolled
      };
      const current = this.getUnifiedStatus(app);
      if (current === '대기') {
        app.stage1_result = '합격';
        app.final_result = '최초합';
      } else if (current === '최초합' || current === '추가합') {
        app.stage1_result = '합격';
        app.final_result = '대기'; // 1차만 합격한 상태
        app.is_enrolled = false;
      } else if (current === '1차합') {
        app.stage1_result = '합격';
        app.final_result = '예비'; // 예비 상태
      } else if (current === '예비') {
        app.stage1_result = '불합격';
        app.final_result = '불합격';
        app.is_enrolled = false;
      } else { // '불합' -> '대기'
        app.stage1_result = '대기';
        app.final_result = '대기';
        app.is_enrolled = false;
      }
      await this.updateResult(app, () => {
        app.stage1_result = prev.stage1_result;
        app.final_result = prev.final_result;
        app.is_enrolled = prev.is_enrolled;
      });
    },

    // 1차 결과 순환 토글 (대기 -> 1차합 -> 1차불합 -> 대기, 불필요한 '-' 삭제)
    async toggleStage1(app) {
      const prevStage1 = app.stage1_result;
      const cycle = ['대기', '합격', '불합격'];
      const currentIdx = cycle.indexOf(app.stage1_result || '대기');
      const nextVal = cycle[(currentIdx + 1) % cycle.length];
      app.stage1_result = nextVal;
      await this.updateResult(app, () => {
        app.stage1_result = prevStage1;
      });
    },

    // 최종 결과 드롭다운 변경 시
    async onFinalResultChange(app) {
      const prevSnap = app && app.id != null ? this._pendingPrevState.get(app.id) : null;
      const prevEnrolled = prevSnap ? prevSnap.is_enrolled : app.is_enrolled;
      if (app.final_result === '불합격' || app.final_result === '대기') {
        app.is_enrolled = false;
      }
      const ok = await this.updateResult(app, () => {
        if (prevSnap) {
          app.final_result = prevSnap.final_result;
        }
        app.is_enrolled = prevEnrolled;
      });
      if (ok) {
        this.rememberAppState(app);
      }
    },

    // 🌟 예비번호 입력 시 좌측 상태를 자동으로 '예비'로 즉시 변경
    onWaitlistInput(app, event) {
      if (!app) return;
      const rawVal = event?.target?.value ?? app.waitlist_no;
      const num = Number(rawVal);
      if (rawVal !== null && rawVal !== '' && !isNaN(num) && num > 0) {
        if (app.final_result !== '예비') {
          app.final_result = '예비';
          if (app.stage1_result === '불합격') {
            app.stage1_result = '합격';
          }
        }
      }
    },

    // 🌟 예비번호 변경 완료 시(엔터 또는 포커스 아웃) 저장
    async onWaitlistChange(app, event) {
      if (!app) return;
      const prevSnap = app.id != null ? this._pendingPrevState.get(app.id) : null;
      this.onWaitlistInput(app, event);
      const ok = await this.updateResult(app, () => {
        if (prevSnap) {
          app.waitlist_no = prevSnap.waitlist_no;
          app.final_result = prevSnap.final_result;
          app.stage1_result = prevSnap.stage1_result;
        }
      });
      if (ok) {
        this.rememberAppState(app);
      }
    },

    // 최종 등록 토글 (학생당 1개만 허용)
    async toggleEnrolled(app) {
      if (app.final_result === '불합격') return;
      const prevStates = [];
      const nextState = !app.is_enrolled;
      if (nextState) {
        // 동일 학생의 다른 모든 원서 등록 해제
        this.applications.forEach(a => {
          if (a.student_name === app.student_name) {
            prevStates.push({ target: a, is_enrolled: a.is_enrolled });
            a.is_enrolled = false;
          }
        });
      } else {
        prevStates.push({ target: app, is_enrolled: app.is_enrolled });
      }
      app.is_enrolled = nextState;
      await this.updateResult(app, () => {
        for (const item of prevStates) {
          item.target.is_enrolled = item.is_enrolled;
        }
      });
    },

    // 서버로 단건 업데이트 전송
    async updateResult(app, onErrorRollback = null) {
      try {
        const payload = {
          stage1_result: app.stage1_result,
          final_result: app.final_result,
          waitlist_no: app.waitlist_no !== '' && app.waitlist_no !== null ? Number(app.waitlist_no) : null,
          is_enrolled: app.is_enrolled
        };

        await axios.patch(`${API_BASE_URL}/api/applications/${app.id}/result`, payload);
        return true;
      } catch (err) {
        if (typeof onErrorRollback === 'function') {
          onErrorRollback();
        }
        console.error('결과 저장 실패:', err);
        alert('저장에 실패했습니다. 다시 시도해 주세요.');
        return false;
      }
    },

    shortApplyType(type) {
      const t = String(type || '').trim();
      if (t === '기회균형') return '기균';
      if (t === '특성화') return '특성';
      return t;
    },
    getSpecialChipClass(type) {
      if (type === '특성화') return 'spe';
      if (type === '농어촌') return 'rural';
      if (type === '기회균형') return 'opp';
      if (type === '재직자') return 'worker';
      if (type === '일반') return 'gen';
      if (type === '학사') return 'bac';
      return '';
    },

    getPeerTrackClass(track) {
      const cls = this.getSpecialChipClass(track);
      if (cls) return `track-${cls}`;
      const t = String(track || '').trim();
      if (t.includes('학사')) return 'track-bac';
      if (t.includes('일반')) return 'track-gen';
      return 'track-gen';
    }
  }
};
</script>
