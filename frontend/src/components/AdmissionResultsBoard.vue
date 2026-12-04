<template>
  <div class="results-board-container">
    <!-- 1. 상단 타이틀 & 뷰 전환 헤더 -->
    <div class="board-header-card">
      <div class="board-title-group">
        <h2 class="board-title">
          <span>2026학년도 편입 전형 결과 및 합격 현황판</span>
          <span class="board-title-badge">실시간 동기화</span>
        </h2>
        <p class="board-subtitle">
          지원 학생들의 1차 합격 여부, 예비번호 변동, 최초/추가 합격 및 최종 진학 등록을 한 화면에서 일괄 관리합니다.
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

    <!-- 2. 핵심 통계 대시보드 (군더더기 없는 모던 미니멀 스타일) -->
    <div class="stats-grid">
      <div class="stat-card">
        <div class="stat-info">
          <span class="stat-label">총 지원 건수</span>
          <span class="stat-val">{{ stats.total_applications }}<span class="stat-val-unit">건</span></span>
          <span class="stat-sub">전체 {{ totalStudentCount }}명 중 {{ stats.unique_students }}명 지원</span>
        </div>
      </div>

      <div class="stat-card">
        <div class="stat-info">
          <span class="stat-label">1차 합격</span>
          <span class="stat-val stat-stage1">{{ stats.stage1_pass }}<span class="stat-val-unit">건</span></span>
          <span class="stat-sub">서류/면접 대상</span>
        </div>
      </div>

      <div class="stat-card">
        <div class="stat-info">
          <span class="stat-label">최초 합격</span>
          <span class="stat-val stat-initial">{{ stats.final_initial }}<span class="stat-val-unit">건</span></span>
          <span class="stat-sub">정규 최초 합격</span>
        </div>
      </div>

      <div class="stat-card">
        <div class="stat-info">
          <span class="stat-label">예비 대기</span>
          <span class="stat-val stat-reserve">{{ stats.final_reserve }}<span class="stat-val-unit">건</span></span>
          <span class="stat-sub">충원 대기중</span>
        </div>
      </div>

      <div class="stat-card">
        <div class="stat-info">
          <span class="stat-label">추가 합격</span>
          <span class="stat-val stat-added">{{ stats.final_added }}<span class="stat-val-unit">건</span></span>
          <span class="stat-sub">차수/전화 추합</span>
        </div>
      </div>

      <div class="stat-card">
        <div class="stat-info">
          <span class="stat-label">최종 진학 등록</span>
          <span class="stat-val stat-enrolled">{{ stats.enrolled }}<span class="stat-val-unit">명</span></span>
          <span class="stat-sub">진학 확정생</span>
        </div>
      </div>
    </div>

    <!-- 3. 검색 및 필터 툴바 -->
    <div class="filter-toolbar">
      <div class="search-box">
        <Search :size="16" :stroke-width="2" color="#64748b" />
        <input
          v-model="searchKeyword"
          type="text"
          placeholder="학생 이름, 지원 대학, 학과명 검색..."
        />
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
      <div class="results-table-wrap">
        <table class="results-table matrix-table">
          <thead>
            <tr>
              <th class="matrix-sticky-col matrix-col-header" style="width: 85px; min-width: 85px; max-width: 85px; text-align: center;">
                학생명
              </th>
              <th class="matrix-sticky-type matrix-col-header" style="width: 55px; min-width: 55px; max-width: 55px; text-align: center;">
                구분
              </th>
              <th class="matrix-sticky-dept matrix-col-header" style="width: 55px; min-width: 55px; max-width: 55px; text-align: center;">
                계열
              </th>
              <th
                v-for="univ in matrixUnivHeaders"
                :key="univ"
                class="matrix-col-header matrix-univ-th"
              >
                <div class="matrix-univ-name" :title="univ">{{ univ }}</div>
              </th>
            </tr>
          </thead>
          <tbody>
            <tr v-if="matrixStudentRows.length === 0">
              <td :colspan="3 + matrixUnivHeaders.length" class="empty-state">
                <Inbox :size="32" :stroke-width="1.5" />
                <p>일치하는 지원 학생 및 결과가 없습니다.</p>
              </td>
            </tr>

            <tr
              v-for="row in matrixStudentRows"
              :key="row.student_name"
              :class="['matrix-row', { 'row-has-enrolled': row.hasEnrolled, 'row-no-apps': !row.hasApps }]"
            >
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

              <!-- 3) 가로 대학 열 셀 -->
              <td
                v-for="univ in matrixUnivHeaders"
                :key="univ"
                :class="['matrix-cell', {
                  'cell-applied': !!row.appsByUniv[univ],
                  'cell-not-applied': !row.appsByUniv[univ] && isNotApplied(row.student_name, univ),
                  'cell-empty-add': !row.appsByUniv[univ] && !isNotApplied(row.student_name, univ),
                  'cell-editing': majorEditor.open && majorEditor.studentName === row.student_name && majorEditor.univ === univ,
                  'cell-enrolled': row.appsByUniv[univ] && row.appsByUniv[univ].is_enrolled,
                  'cell-stage1-pass': row.appsByUniv[univ] && getUnifiedStatus(row.appsByUniv[univ]) === '1차합',
                  'cell-final-pass': row.appsByUniv[univ] && (getUnifiedStatus(row.appsByUniv[univ]) === '최초합' || getUnifiedStatus(row.appsByUniv[univ]) === '추가합'),
                  'cell-reserve': row.appsByUniv[univ] && getUnifiedStatus(row.appsByUniv[univ]) === '예비'
                }]"
              >
                <!-- 지원한 학교인 경우: 단일 원클릭 토글 (대기->최초합->1차합->예비->불합) + 바로 옆 예비번호 -->
                <div v-if="row.appsByUniv[univ]" class="matrix-cell-content">
                  <div class="matrix-cell-row">
                    <!-- 원클릭 순환 토글 버튼 -->
                    <button
                      class="matrix-status-btn"
                      :data-status="getUnifiedStatus(row.appsByUniv[univ])"
                      @click="cycleUnifiedStatus(row.appsByUniv[univ])"
                      title="클릭하여 결과 변경: 대기 ➔ 최초합 ➔ 1차합 ➔ 예비 ➔ 불합"
                    >
                      {{ getUnifiedStatus(row.appsByUniv[univ]) }}
                    </button>

                    <!-- 옆에 붙은 예비번호 입력창 (화살표 제거) -->
                    <div class="matrix-waitlist-box">
                      <input
                        type="number"
                        min="1"
                        max="999"
                        v-model.number="row.appsByUniv[univ].waitlist_no"
                        @input="onWaitlistInput(row.appsByUniv[univ], $event)"
                        @change="onWaitlistChange(row.appsByUniv[univ], $event)"
                        @keyup.enter="$event.target.blur()"
                        placeholder="예비"
                        class="matrix-waitlist-input no-spinner"
                      />
                      <span class="matrix-waitlist-unit">번</span>
                    </div>
                  </div>

                  <!-- 클릭하여 학과 / 전형 변경 -->
                  <button
                    type="button"
                    class="matrix-major-btn"
                    :title="`${row.appsByUniv[univ].major} (클릭하여 학과·전형 변경 또는 삭제)`"
                    @click.stop="openMajorEditor($event, { mode: 'edit', app: row.appsByUniv[univ], studentDepartment: row.department })"
                  >
                    <span
                      v-if="shouldShowAppTrackChip(row.appsByUniv[univ], row)"
                      :class="['spe-chip', getSpecialChipClass(row.appsByUniv[univ].apply_type)]"
                    >
                      {{ row.appsByUniv[univ].apply_type }}
                    </span>
                    <span class="matrix-major-label">{{ row.appsByUniv[univ].major }}</span>
                    <Pencil :size="10" :stroke-width="2" class="major-edit-icon" />
                  </button>
                </div>

                <!-- 지원안함으로 표시된 학교 -->
                <div v-else-if="isNotApplied(row.student_name, univ)" class="matrix-not-applied-box">
                  <button
                    type="button"
                    class="matrix-not-applied-pill"
                    :title="`${row.student_name} · ${univ} 지원안함 (클릭하여 해제)`"
                    @click.stop="toggleNotApplied(row.student_name, univ, false)"
                  >
                    <span class="not-applied-label">지원안함</span>
                    <span class="not-applied-undo-hint">해제</span>
                  </button>
                  <button
                    type="button"
                    class="matrix-not-applied-add-btn"
                    :title="`${row.student_name} - ${univ} 원서 추가`"
                    aria-label="원서 추가"
                    @click.stop="openMajorEditor($event, { mode: 'add', studentName: row.student_name, univ, studentDepartment: row.department })"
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
                      :title="`${row.student_name} - ${univ} 원서 추가`"
                      @click.stop="openMajorEditor($event, { mode: 'add', studentName: row.student_name, univ, studentDepartment: row.department })"
                    >
                      <Plus :size="11" :stroke-width="2.4" />
                      <span>추가</span>
                    </button>
                    <button
                      type="button"
                      class="matrix-quick-skip-btn"
                      :title="`${row.student_name} · ${univ} 지원안함 표시`"
                      aria-label="지원안함"
                      @click.stop="toggleNotApplied(row.student_name, univ, true)"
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
        class="student-card"
      >
        <div class="student-card-header" @click="toggleStudent(group.student_name)">
          <div class="student-profile">
            <div class="student-avatar">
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
                <th>지원 학과 (클릭 시 변경)</th>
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
                  <button
                    type="button"
                    class="grouped-major-btn"
                    title="클릭하여 학과·전형 변경 또는 삭제"
                    @click.stop="openMajorEditor($event, { mode: 'edit', app, studentDepartment: group.department })"
                  >
                    <span class="major-text">{{ app.major }}</span>
                    <span v-if="shouldShowAppTrackChip(app, group)" :class="['spe-chip', getSpecialChipClass(app.apply_type)]">
                      {{ app.apply_type }}
                    </span>
                    <Pencil :size="11" :stroke-width="2" class="major-edit-icon" />
                  </button>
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
        <label class="major-closed-toggle">
          <input type="checkbox" v-model="majorEditor.showClosed" />
          <span>미모집(0명) 포함</span>
        </label>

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
  Check,
  Trash2,
  X
} from 'lucide-vue-next';
import '../styles/AdmissionResultsBoard.css';

const API_BASE_URL = (typeof window !== 'undefined' && (window.location.hostname === 'localhost' || window.location.hostname === '127.0.0.1'))
  ? 'http://127.0.0.1:8000'
  : 'https://peer-score-finder.onrender.com';

export default {
  name: 'AdmissionResultsBoard',
  emits: ['select-student'],
  components: {
    Table,
    Users,
    RotateCw,
    Search,
    Inbox,
    User,
    ChevronDown,
    Pencil,
    Plus,
    Check,
    Trash2,
    X
  },
  data() {
    return {
      loading: false,
      viewMode: 'table', // 'table' (기본값) | 'grouped'
      searchKeyword: '',
      filterTrack: 'ALL',
      filterDept: 'ALL',
      filterStage1: 'ALL',
      filterFinal: 'ALL',
      tableGroupByStudent: true, // 빠른 표에서 학생별 구분선 및 음영 그룹핑
      stats: {
        total_applications: 0,
        unique_students: 0,
        total_students: 0,
        stage1_pass: 0,
        final_initial: 0,
        final_reserve: 0,
        final_added: 0,
        final_fail: 0,
        enrolled: 0
      },
      students: [],
      applications: [],
      notAppliedList: [],
      expandedStudents: {},
      univMajorsCache: {},
      applyTypeOptions: ['학사', '일반', '특성화', '농어촌', '기회균형', '재직자'],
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
  computed: {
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

    totalStudentCount() {
      if (this.students && this.students.length > 0) return this.students.length;
      if (this.stats && this.stats.total_students > 0) return this.stats.total_students;
      return this.stats.unique_students || 0;
    },

    notAppliedKeySet() {
      const s = new Set();
      (this.notAppliedList || []).forEach(item => {
        if (item && item.student_name && item.univ) {
          s.add(`${item.student_name}|||${item.univ}`);
        }
      });
      return s;
    },

    // 🌟 [매트릭스 빠른 표] 가로 열: 학생들이 실제 지원한 대학 목록 (선호 순위 순 정렬)
    matrixUnivHeaders() {
      const set = new Set();
      this.filteredApplications.forEach(a => {
        if (a.univ) set.add(a.univ);
      });
      if (this.filterStage1 === 'ALL' && this.filterFinal === 'ALL' && !this.searchKeyword.trim()) {
        (this.notAppliedList || []).forEach(item => {
          if (item && item.univ) set.add(item.univ);
        });
      }
      if (set.size === 0 && this.applications.length > 0) {
        this.applications.forEach(a => {
          if (a.univ) set.add(a.univ);
        });
      }
      const univs = Array.from(set);

      // 주요 대학 서열 목록 (서성한 중경외시 건동홍 국숭세단 광명상가 인가경 여대 한성항공)
      const ORDER_PATTERNS = [
        '서강', '성균관', '한양',
        '중앙', '경희', '한국외', '외국어', '시립',
        '건국', '동국', '홍익',
        '국민', '숭실', '세종', '단국',
        '광운', '명지', '상명', '가톨릭',
        '인하', '인천', '가천', '경기', '아주',
        '이화', '숙명', '동덕', '덕성', '서울여',
        '한성', '항공'
      ];

      function getUnivRank(name) {
        for (let i = 0; i < ORDER_PATTERNS.length; i++) {
          if (name.includes(ORDER_PATTERNS[i])) return i;
        }
        return 999;
      }

      return univs.sort((a, b) => {
        const rA = getUnivRank(a);
        const rB = getUnivRank(b);
        if (rA !== rB) return rA - rB;
        return a.localeCompare(b, 'ko');
      });
    },

    // 🌟 [매트릭스 빠른 표] 세로 행: 듀이카 전체 학생 기준 행 데이터 (지원 학과가 없어도 모두 표시)
    matrixStudentRows() {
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

      const rows = [];
      baseStudents.forEach((studentInfo, sName) => {
        const matchingApps = filteredAppMap[sName] || [];

        if (hasResultFilter && matchingApps.length === 0) return;

        if (this.filterTrack !== 'ALL' && this.getStudentTrack(studentInfo) !== this.filterTrack) return;
        if (this.filterDept !== 'ALL') {
          if (!studentInfo.department || !studentInfo.department.includes(this.filterDept)) return;
        }

        if (kw) {
          const nameMatched = sName.toLowerCase().includes(kw);
          if (!nameMatched && matchingApps.length === 0) return;
        }

        const row = {
          student_name: sName,
          department: studentInfo.department,
          student_track: studentInfo.student_track,
          appsByUniv: {},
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
    }
  },
  mounted() {
    this.loadData();
    window.addEventListener('mousedown', this.handleOutsideClick);
    window.addEventListener('keydown', this.handleKeydown);
    window.addEventListener('resize', this.closeMajorEditor);
  },
  beforeUnmount() {
    window.removeEventListener('mousedown', this.handleOutsideClick);
    window.removeEventListener('keydown', this.handleKeydown);
    window.removeEventListener('resize', this.closeMajorEditor);
    if (this.toast.timer) clearTimeout(this.toast.timer);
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

    async openMajorEditor(event, { mode, app = null, studentName = '', univ = '', studentDepartment = '' }) {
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
      const defaultTrack = (mode === 'edit' && app.apply_type)
        ? app.apply_type
        : this.getStudentTrack({ department: resolvedDept, student_track: app && app.student_track });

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
      this.majorEditor.confirmDelete = false;
      this.majorEditor.saving = false;
      this.majorEditor.top = Math.round(top);
      this.majorEditor.left = Math.round(left);

      this.$nextTick(() => {
        if (this.$refs.majorSearchInput) {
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
        if (this.majorEditor.open && this.majorEditor.univ === resolvedUniv) {
          this.majorEditor.majors = list;
        }
      } catch (err) {
        console.error('대학 학과 목록 로드 실패:', err);
      } finally {
        this.majorEditor.loading = false;
      }
    },

    closeMajorEditor() {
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
      if (t === '재직자') return (item.worker || 0) === 0;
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
      if (item.worker > 0) parts.push(`재${item.worker}`);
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
            this.recalculateStats();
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
      return this.notAppliedKeySet.has(`${studentName}|||${univ}`);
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
        this.recalculateStats();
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

    async loadData() {
      this.loading = true;
      try {
        const res = await axios.get(`${API_BASE_URL}/api/applications/results-board`);
        if (res.data) {
          this.stats = res.data.stats || this.stats;
          this.students = res.data.students || [];
          this.applications = res.data.applications || [];
          this.notAppliedList = res.data.not_applied || [];
        }
      } catch (err) {
        console.error('결과 현황판 로드 오류:', err);
      } finally {
        this.loading = false;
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

    // 🌟 한 번 누를 때마다 순환: 대기 ➔ 최초합/추가합 ➔ 1차합 ➔ 예비 ➔ 불합 ➔ 대기
    async cycleUnifiedStatus(app) {
      const current = this.getUnifiedStatus(app);
      if (current === '대기') {
        app.stage1_result = '합격';
        app.final_result = '최초합';
      } else if (current === '최초합' || current === '추가합') {
        app.stage1_result = '합격';
        app.final_result = '대기'; // 1차만 합격한 상태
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
      }
      await this.updateResult(app);
    },

    // 1차 결과 순환 토글 (대기 -> 1차합 -> 1차불합 -> 대기, 불필요한 '-' 삭제)
    async toggleStage1(app) {
      const cycle = ['대기', '합격', '불합격'];
      const currentIdx = cycle.indexOf(app.stage1_result || '대기');
      const nextVal = cycle[(currentIdx + 1) % cycle.length];
      app.stage1_result = nextVal;
      await this.updateResult(app);
    },

    // 최종 결과 드롭다운 변경 시
    async onFinalResultChange(app) {
      if (app.final_result === '불합격') {
        app.is_enrolled = false;
      }
      await this.updateResult(app);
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
      this.onWaitlistInput(app, event);
      await this.updateResult(app);
    },

    // 최종 등록 토글 (학생당 1개만 허용)
    async toggleEnrolled(app) {
      const nextState = !app.is_enrolled;
      if (nextState) {
        // 동일 학생의 다른 모든 원서 등록 해제
        this.applications.forEach(a => {
          if (a.student_name === app.student_name) {
            a.is_enrolled = false;
          }
        });
      }
      app.is_enrolled = nextState;
      await this.updateResult(app);
    },

    // 서버로 단건 업데이트 전송
    async updateResult(app) {
      try {
        const payload = {
          stage1_result: app.stage1_result,
          final_result: app.final_result,
          waitlist_no: app.waitlist_no !== '' && app.waitlist_no !== null ? Number(app.waitlist_no) : null,
          is_enrolled: app.is_enrolled
        };

        await axios.patch(`${API_BASE_URL}/api/applications/${app.id}/result`, payload);
        
        // 로컬 통계 재계산
        this.recalculateStats();
      } catch (err) {
        console.error('결과 저장 실패:', err);
        alert('저장에 실패했습니다. 다시 시도해 주세요.');
      }
    },

    recalculateStats() {
      const apps = this.applications;
      this.stats.total_applications = apps.length;
      this.stats.unique_students = new Set(apps.map(a => a.student_name)).size;
      this.stats.stage1_pass = apps.filter(a => a.stage1_result === '합격').length;
      this.stats.final_initial = apps.filter(a => a.final_result === '최초합').length;
      this.stats.final_reserve = apps.filter(a => a.final_result === '예비').length;
      this.stats.final_added = apps.filter(a => a.final_result === '추가합').length;
      this.stats.final_fail = apps.filter(a => a.final_result === '불합격').length;
      this.stats.enrolled = apps.filter(a => a.is_enrolled).length;
    },

    getSpecialChipClass(type) {
      if (type === '특성화') return 'spe';
      if (type === '농어촌') return 'rural';
      if (type === '기회균형') return 'opp';
      if (type === '재직자') return 'worker';
      if (type === '일반') return 'gen';
      if (type === '학사') return 'bac';
      return '';
    }
  }
};
</script>
