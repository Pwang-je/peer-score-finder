<template>
  <div class="strategy-root">
  <div class="strategy-container">
    <!-- 서버 깨어남(Cold Start) 대기 안내 배너 -->
    <div v-if="isInitialLoading" class="wakeup-banner">
      <span class="spinner"></span>
      <span>서버와 데이터베이스를 연결하고 있습니다. 첫 접속 시 최대 30~40초 정도 소요될 수 있으니 새로고침하지 말고 잠시만 기다려 주세요...</span>
    </div>

    <!-- 상단 헤더 & 모드 전환 탭 -->
    <div class="header-card">
      <div class="header-left">
        <h2 @dblclick="cycleStealthPlacementMode" class="stealth-title-trigger">2026학년도 편입학 원서 지원 관리</h2>
        <p class="sub-desc">
          학교별 모집요강·학점은행제 지원자격 및 학생별 빠른 원서 담기<span v-if="stealthPlacementMode === 1" class="stealth-active-dot" aria-hidden="true">·</span>
        </p>
      </div>

      <div class="header-right-actions">
        <button @click="showQuotaModal = true" class="btn-upload-quota">
          <FileSpreadsheet :size="14" :stroke-width="2" />
          <span>모집요강 엑셀 등록</span>
        </button>

        <div class="tab-controls">
          <button
            :class="['tab-btn', currentTab === 'univ' ? 'active' : '']"
            @click="currentTab = 'univ'"
          >
            <School :size="15" :stroke-width="2" />
            <span>학교별 모집요강</span>
          </button>
          <button
            :class="['tab-btn', currentTab === 'student' ? 'active' : '']"
            @click="currentTab = 'student'"
          >
            <User :size="15" :stroke-width="2" />
            <span>학생별 지원 현황</span>
          </button>
        </div>
      </div>
    </div>

    <!-- 모집요강 엑셀 업로드 모달 -->
    <div v-if="showQuotaModal" class="modal-backdrop" @click.self="showQuotaModal = false">
      <div class="modal-box">
        <div class="modal-header">
          <h3 style="display: flex; align-items: center; gap: 8px;">
            <FileSpreadsheet :size="18" :stroke-width="2" />
            <span>대학별 모집요강 엑셀 일괄 업로드</span>
          </h3>
          <button @click="showQuotaModal = false" class="close-btn">&times;</button>
        </div>
        <div class="modal-body">
          <p class="guide-text">
            엑셀(.xlsx) 또는 CSV 파일의 첫 번째 행에 아래 컬럼명을 맞춰서 올려주세요.<br>
            <strong>필수 컬럼:</strong> <code>대학</code>, <code>계열</code>, <code>학과명</code>, <code>일반정원</code>, <code>학사정원</code>
          </p>
          <div class="sample-table-wrap">
            <table class="sample-table">
              <thead>
                <tr><th>대학</th><th>계열</th><th>학과명</th><th>일반정원</th><th>학사정원</th></tr>
              </thead>
              <tbody>
                <tr><td>국민대학교</td><td>자연</td><td>기계공학부</td><td>20</td><td>4</td></tr>
                <tr><td>건국대학교</td><td>인문</td><td>경영학과</td><td>18</td><td>3</td></tr>
              </tbody>
            </table>
          </div>
          <input type="file" ref="quotaFileInput" accept=".xlsx, .xls, .csv" class="file-input" />
        </div>
        <div class="modal-footer">
          <button @click="showQuotaModal = false" class="btn-cancel">닫기</button>
          <button @click="uploadQuotaFile" :disabled="isUploadingQuota" class="btn-submit">
            {{ isUploadingQuota ? '업로드 중...' : 'DB에 일괄 등록' }}
          </button>
        </div>
      </div>
    </div>

    <!-- 🔐 선생님 전용 배치참고표 관리 모달 (Ctrl+Shift+. 또는 2단계 패널에서만 접근 가능) -->
    <div v-if="showPlacementManageModal" class="modal-backdrop" @click.self="showPlacementManageModal = false">
      <div class="modal-box placement-manage-modal">
        <div class="modal-header">
          <h3 style="display: flex; align-items: center; gap: 8px;">
            <span>배치참고표 관리 (관리자 전용)</span>
            <span class="placement-total-chip">총 {{ placementRankList.length }}건</span>
          </h3>
          <button @click="showPlacementManageModal = false" class="close-btn">&times;</button>
        </div>
        <div class="modal-body">
          <div class="placement-modal-tabs">
            <button
              type="button"
              :class="['pm-tab-btn', { active: placementModalTab === 'excel' }]"
              @click="placementModalTab = 'excel'"
            >
              엑셀 일괄 등록
            </button>
            <button
              type="button"
              :class="['pm-tab-btn', { active: placementModalTab === 'list' }]"
              @click="placementModalTab = 'list'"
            >
              등록 목록 ({{ placementRankList.length }})
            </button>
            <button
              type="button"
              :class="['pm-tab-btn', { active: placementModalTab === 'paste' }]"
              @click="placementModalTab = 'paste'"
            >
              텍스트 붙여넣기
            </button>
          </div>

          <!-- 탭 A: 엑셀 파일 업로드 -->
          <div v-if="placementModalTab === 'excel'" class="pm-excel-section">
            <p class="guide-text">
              <strong>일반편입</strong>과 <strong>학사편입</strong> 순위가 다르므로, 엑셀에 <code>구분</code>(일반/학사) 컬럼을 넣거나 시트 이름에 <code>일반</code>/<code>학사</code>를 구분해 올려주세요.<br>
              필수 컬럼: <code>대학</code>, <code>계열(인문/자연)</code>, <code>구분(일반/학사)</code>, <code>학과명</code>, <code>순위</code>
            </p>
            <div class="pm-excel-actions-top">
              <button type="button" @click="downloadPlacementTemplate" class="btn-template-dl">
                <Download :size="14" :stroke-width="2" />
                <span>배치참고표 엑셀 양식 다운로드 (.xlsx)</span>
              </button>
            </div>
            <div class="pm-excel-defaults-row">
              <div class="pm-default-field">
                <label>파일 내 계열 생략 시 기본값</label>
                <select v-model="placementExcelDefaultDept" class="pm-filter-select">
                  <option value="">파일 컬럼/시트명 기준 자동</option>
                  <option value="인문">인문</option>
                  <option value="자연">자연</option>
                </select>
              </div>
              <div class="pm-default-field">
                <label>파일 내 구분 생략 시 기본값</label>
                <select v-model="placementExcelDefaultType" class="pm-filter-select">
                  <option value="">파일 컬럼/시트명 기준 자동</option>
                  <option value="학사">학사</option>
                  <option value="일반">일반</option>
                </select>
              </div>
            </div>
            <div class="file-upload-row">
              <label class="file-input-label">업로드할 엑셀 파일 선택 (.xlsx, .xls, .csv)</label>
              <input type="file" ref="placementExcelInput" accept=".xlsx, .xls, .csv" class="file-input" />
            </div>
            <label class="pm-replace-check">
              <input type="checkbox" v-model="placementReplaceAll" />
              <span>기존 배치표 데이터를 모두 지우고 새로 교체하기</span>
            </label>
          </div>

          <!-- 탭 B: 등록 목록 -->
          <div v-else-if="placementModalTab === 'list'" class="pm-list-section">
            <div class="pm-filter-row">
              <select v-model="placementFilterUniv" class="pm-filter-select">
                <option value="ALL">전체 대학</option>
                <option v-for="u in sortedUnivList" :key="u" :value="u">{{ u }}</option>
              </select>
              <select v-model="placementFilterDept" class="pm-filter-select small">
                <option value="ALL">전체 계열</option>
                <option value="인문">인문</option>
                <option value="자연">자연</option>
              </select>
              <select v-model="placementFilterType" class="pm-filter-select small">
                <option value="ALL">학사+일반</option>
                <option value="학사">학사</option>
                <option value="일반">일반</option>
              </select>
            </div>

            <div v-if="filteredPlacementModalRows.length === 0" class="pm-empty-box">
              조건에 맞는 배치참고표 데이터가 없습니다.<br>
              <strong>[엑셀 일괄 등록]</strong> 탭에서 엑셀 파일을 올리시거나, 채팅창에 엑셀 파일을 첨부해 주세요.
            </div>

            <div v-else class="pm-table-wrap">
              <table class="sample-table pm-table">
                <thead>
                  <tr>
                    <th>대학</th>
                    <th>계열</th>
                    <th>구분</th>
                    <th>순위</th>
                    <th>학과명</th>
                    <th>비고</th>
                    <th></th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="item in filteredPlacementModalRows" :key="item.id">
                    <td>{{ item.univ }}</td>
                    <td>{{ item.dept }}</td>
                    <td>{{ item.apply_type || '학사' }}</td>
                    <td><strong>{{ item.rank_order }}위</strong></td>
                    <td>{{ item.major }}</td>
                    <td>{{ item.score_band || item.note || '-' }}</td>
                    <td>
                      <button type="button" @click="deletePlacementItem(item.id)" class="pm-del-btn" title="삭제">✕</button>
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>

          <!-- 탭 C: 텍스트 붙여넣기 -->
          <div v-else class="pm-paste-section">
            <p class="guide-text">
              한 줄에 하나씩 <strong>쉼표(,)</strong> 또는 <strong>탭(엑셀 복사)</strong>으로 구분해 붙여넣으세요.<br>
              형식: <code>대학명, 계열(인문/자연), 구분(일반/학사), 학과명, 순위, 비고(선택)</code>
            </p>
            <textarea
              v-model="placementPasteText"
              rows="9"
              class="pm-paste-textarea"
              placeholder="예시:&#10;서강대학교, 인문, 일반, 경영학부, 1&#10;서강대학교, 인문, 학사, 경제학과, 1&#10;서강대학교, 자연, 일반, 컴퓨터공학과, 1"
            ></textarea>
            <label class="pm-replace-check">
              <input type="checkbox" v-model="placementReplaceAll" />
              <span>기존 배치표 데이터를 모두 지우고 새로 교체하기</span>
            </label>
          </div>
        </div>
        <div class="modal-footer">
          <span v-if="placementModalStatus" class="pm-status-msg">{{ placementModalStatus }}</span>
          <button type="button" @click="showPlacementManageModal = false" class="btn-cancel">닫기</button>
          <button
            v-if="placementModalTab === 'excel'"
            type="button"
            @click="uploadPlacementExcelFile"
            :disabled="isSavingPlacement"
            class="btn-submit"
          >
            {{ isSavingPlacement ? '업로드 중...' : '엑셀 DB에 저장하기' }}
          </button>
          <button
            v-else-if="placementModalTab === 'paste'"
            type="button"
            @click="submitPlacementPaste"
            :disabled="isSavingPlacement || !placementPasteText.trim()"
            class="btn-submit"
          >
            {{ isSavingPlacement ? '저장 중...' : 'DB에 저장하기' }}
          </button>
        </div>
      </div>
    </div>

    <!-- 기출문제 성적 엑셀 일괄 업로드 모달 -->
    <div v-if="showPastExamExcelModal" class="modal-backdrop" @click.self="showPastExamExcelModal = false">
      <div class="modal-box">
        <div class="modal-header">
          <h3 style="display: flex; align-items: center; gap: 8px;">
            <FileSpreadsheet :size="18" :stroke-width="2" />
            <span>기출문제 성적 엑셀 일괄 업로드</span>
          </h3>
          <button @click="showPastExamExcelModal = false" class="close-btn">&times;</button>
        </div>
        <div class="modal-body">
          <p class="guide-text">
            엑셀(.xlsx) 파일의 첫 행에 아래 4개 컬럼을 필수로 입력해 주세요.<br>
            <strong>필수 컬럼:</strong> <code>학생 이름</code>, <code>기출 년도</code>, <code>내 총점</code>, <code>평균</code><br>
            <strong>선택 컬럼:</strong> <code>구분</code>(인문: 영어 / 자연: 수학 또는 영+수), <code>대학명</code> (미입력 시 현재 선택된 <strong>{{ formUniv || '대학' }}</strong> 자동 적용), <code>메모</code><br>
            <span style="color: #64748b; font-size: 11px;">※ 공인영어(토익) 100% 전형인 인천대, 상명대는 기출 양식 목록에서 제외되었습니다.</span>
          </p>
          <div class="sample-table-wrap">
            <table class="sample-table">
              <thead>
                <tr>
                  <th>학생 이름</th>
                  <th>대학명</th>
                  <th>기출 년도</th>
                  <th>구분</th>
                  <th>내 총점</th>
                  <th>평균</th>
                  <th>메모</th>
                </tr>
              </thead>
              <tbody>
                <tr>
                  <td>{{ selectedStudent || '김도현' }}</td>
                  <td>{{ formUniv || '건국대학교' }}</td>
                  <td>2024</td>
                  <td>영어</td>
                  <td>72.5</td>
                  <td>58.0</td>
                  <td>인문 영어 기출</td>
                </tr>
                <tr>
                  <td>{{ selectedStudent || '김도현' }}</td>
                  <td>{{ formUniv || '건국대학교' }}</td>
                  <td>2024</td>
                  <td>수학</td>
                  <td>68.0</td>
                  <td>55.0</td>
                  <td>자연 수학 기출</td>
                </tr>
                <tr>
                  <td>{{ selectedStudent || '김도현' }}</td>
                  <td>{{ formUniv || '아주대학교' }}</td>
                  <td>2023</td>
                  <td>영+수</td>
                  <td>145.0</td>
                  <td>130.0</td>
                  <td>영수 통합 기출</td>
                </tr>
              </tbody>
            </table>
          </div>
          <div class="template-download-row">
            <button @click="downloadPastExamTemplate" type="button" class="btn-template-dl">
              <Download :size="14" :stroke-width="2" />
              <span>양식 엑셀 파일 다운로드 (.xlsx)</span>
            </button>
          </div>
          <div class="file-upload-row">
            <label class="file-input-label">업로드할 엑셀 파일 선택</label>
            <input type="file" ref="pastExamFileInput" accept=".xlsx, .xls, .csv" class="file-input" />
          </div>
        </div>
        <div class="modal-footer">
          <button @click="showPastExamExcelModal = false" class="btn-cancel">닫기</button>
          <button @click="uploadPastExamExcelFile" :disabled="isUploadingPastExam" class="btn-submit">
            {{ isUploadingPastExam ? '업로드 및 DB 저장 중...' : '기출점수 일괄 등록' }}
          </button>
        </div>
      </div>
    </div>

    <!-- 🎯 지원 전형 선택 모달 (특성화/농어촌/기회균형 선발 학과 담기 시) -->
    <div
      v-if="showTrackSelectModal && trackSelectTarget"
      class="modal-backdrop track-select-backdrop"
      @click.self="closeTrackSelectModal"
    >
      <div class="modal-box track-select-modal">
        <div class="modal-header track-modal-header">
          <div class="track-modal-title-wrap">
            <span class="track-header-icon"><CheckCircle2 :size="18" :stroke-width="2.2" /></span>
            <div>
              <h3>지원 전형 선택</h3>
              <p class="track-header-sub">
                <strong>{{ trackSelectTarget.univ }}</strong> · <strong>{{ trackSelectTarget.major }}</strong>
              </p>
            </div>
          </div>
          <button @click="closeTrackSelectModal" class="close-btn">&times;</button>
        </div>

        <div class="modal-body track-modal-body">
          <p class="track-select-guide">
            원서에 담으실 지원 전형을 선택해 주세요.
          </p>

          <div class="track-options-grid">
            <button
              v-for="opt in trackModalOptions"
              :key="opt.type"
              type="button"
              :class="['track-option-card', opt.badgeClass, { active: currentAppliedTrackType === opt.type }]"
              @click="selectTrackAndApply(opt.type)"
            >
              <div class="track-card-left">
                <span class="track-chip">{{ opt.type }}</span>
                <div class="track-text-group">
                  <strong class="track-label">{{ opt.label }}</strong>
                  <span class="track-desc">{{ opt.desc }}</span>
                </div>
              </div>
              <div class="track-card-right">
                <span class="track-quota-chip">정원 <strong>{{ opt.quota }}</strong></span>
                <span v-if="currentAppliedTrackType === opt.type" class="track-applied-tag">현재 담김 ✓</span>
              </div>
            </button>
          </div>
        </div>

        <div class="modal-footer track-modal-footer">
          <button
            v-if="currentAppliedTrackType"
            @click="removeTargetApplication"
            type="button"
            class="btn-track-remove"
          >
            원서 담기 취소 (삭제)
          </button>
          <button @click="closeTrackSelectModal" class="btn-cancel">닫기</button>
        </div>
      </div>
    </div>

    <!-- 🔄 학생 지원 구분(학사 ↔ 일반) 일괄 전환 모달 -->
    <div
      v-if="showTrackSwitchModal"
      class="modal-backdrop track-select-backdrop"
      @click.self="closeTrackSwitchModal"
    >
      <div class="modal-box track-switch-modal">
        <div class="modal-header track-switch-header">
          <div class="track-switch-title-wrap">
            <span class="track-switch-icon"><ArrowLeftRight :size="17" :stroke-width="2" /></span>
            <div>
              <h3>지원 구분 전환 · {{ selectedStudent }}</h3>
              <p class="track-header-sub">
                원서 전형, 모의고사 소속, 합격 현황판, 배치표 기준이 함께 동기화됩니다.
              </p>
            </div>
          </div>
          <button type="button" @click="closeTrackSwitchModal" class="close-btn">&times;</button>
        </div>

        <div class="modal-body track-switch-body">
          <div class="track-transition-row">
            <span :class="['track-pill-lg', studentProfile.track === '학사' ? 'is-bac' : 'is-gen']">
              {{ studentProfile.track }}편입
            </span>
            <ArrowRight :size="16" :stroke-width="2.2" class="track-arrow-icon" />
            <span :class="['track-pill-lg', 'target', trackSwitchTarget === '학사' ? 'is-bac' : 'is-gen']">
              {{ trackSwitchTarget }}편입
            </span>
          </div>

          <div class="track-switch-options">
            <label class="track-switch-check">
              <input type="checkbox" v-model="trackSwitchSyncApps" />
              <span>
                기존 담긴 <strong>{{ studentProfile.track }}</strong>·미지정 원서
                <strong>{{ convertibleAppsCount }}건</strong>을 <strong>{{ trackSwitchTarget }}</strong>으로 일괄 변경
              </span>
            </label>

            <p v-if="specialTrackAppsCount > 0" class="track-special-note">
              특수전형(농어촌·특성화·기회균형) 원서 {{ specialTrackAppsCount }}건은 기본적으로 유지됩니다.
            </p>
            <label v-if="specialTrackAppsCount > 0 && trackSwitchSyncApps" class="track-switch-check sub">
              <input type="checkbox" v-model="trackSwitchIncludeSpecial" />
              <span>특수전형 {{ specialTrackAppsCount }}건도 {{ trackSwitchTarget }}으로 함께 변경</span>
            </label>
          </div>

          <div v-if="trackSwitchSyncApps && incompatibleAppsPreview.length > 0" class="track-switch-warn-box">
            <div class="warn-box-head">
              <AlertTriangle :size="15" :stroke-width="2.1" />
              <span>{{ trackSwitchTarget }}편입 모집정원 0명 학과 {{ incompatibleAppsPreview.length }}건</span>
            </div>
            <ul class="warn-app-list">
              <li v-for="item in incompatibleAppsPreview" :key="item.id">
                <strong>{{ item.univ }}</strong> · {{ item.major }}
              </li>
            </ul>
            <p class="warn-box-foot">
              전환 후 원서 카드에 <strong>[학과 변경 ➔]</strong> 안내가 표시되어 바로 수정할 수 있습니다.
            </p>
          </div>
        </div>

        <div class="modal-footer track-switch-footer">
          <button type="button" @click="closeTrackSwitchModal" class="btn-cancel" :disabled="isSwitchingTrack">
            취소
          </button>
          <button
            type="button"
            @click="confirmTrackSwitch"
            class="btn-confirm-track-switch"
            :disabled="isSwitchingTrack"
          >
            {{ isSwitchingTrack ? '전환 처리 중...' : `${trackSwitchTarget}편입으로 전환 적용` }}
          </button>
        </div>
      </div>
    </div>

    <!-- ================================================================= -->
    <!-- 탭 1: 학교별 모집요강 현황판 (빠른 대학 칩 + 학점은행제 지원자격) -->
    <!-- ================================================================= -->
    <div v-show="currentTab === 'univ'" class="content-section">
      <!-- 1) 빠른 대학 선택 카드 -->
      <div class="univ-picker-card">
        <div class="univ-picker-top">
          <div class="univ-search-wrap">
            <input
              v-model="univSearchKeyword"
              type="text"
              placeholder="대학명 빠른 검색 (예: 국민, 건국, 한양...)"
              class="quick-input"
            />
            <button v-if="univSearchKeyword" @click="univSearchKeyword = ''" class="input-clear-btn">✕</button>
          </div>

          <!-- 2026/2027 요강 발표교 전용 필터 토글 -->
          <div class="quota-status-filters">
            <button
              :class="['filter-btn', univFilterMode === 'ALL' ? 'active' : '']"
              @click="univFilterMode = 'ALL'"
              title="전체 대학 표시"
            >전체 대학 ({{ univList.length }})</button>
            <button
              :class="['filter-btn highlight-new', univFilterMode === 'NEW' ? 'active' : '']"
              @click="univFilterMode = 'NEW'"
              title="2026/2027 모집요강이 등록된 대학만 모아보기"
            >
              <Sparkles :size="12" :stroke-width="2.5" />
              <span>발표 대학 ({{ newUnivList.length }})</span>
            </button>
          </div>

          <div class="dept-filters">
            <button
              :class="['filter-btn', deptFilter === 'ALL' ? 'active' : '']"
              @click="deptFilter = 'ALL'"
            >전체 계열</button>
            <button
              :class="['filter-btn', deptFilter === '자연' ? 'active' : '']"
              @click="deptFilter = '자연'"
            >자연계열</button>
            <button
              :class="['filter-btn', deptFilter === '인문' ? 'active' : '']"
              @click="deptFilter = '인문'"
            >인문계열</button>
          </div>

          <div class="legend-box">
            <span class="legend-item"><span class="badge bac">학사</span> 학사지원</span>
            <span class="legend-item"><span class="badge gen">일반</span> 일반지원</span>
          </div>
        </div>

        <!-- 대학 칩 그리드 -->
        <div class="univ-chip-box">
          <button
            v-for="u in filteredUnivListTab1"
            :key="u"
            :class="['univ-chip', { active: selectedUniv === u, 'is-new-quota': isNewQuotaUniv(u) }]"
            @click="selectTab1Univ(u)"
            :title="isNewQuotaUniv(u) ? `${u} (2026 모집요강 등록 대학)` : `${u} (전년도 정원 기준)`"
          >
            <span class="chip-name">{{ u }}</span>
            <span v-if="isNewQuotaUniv(u)" class="chip-new-dot" title="모집요강 등록 대학">●</span>
          </button>
        </div>
      </div>

      <!-- 2) 학점은행제 학생 지원자격 안내/편집 박스 -->
      <div class="eligibility-card">
        <div class="eligibility-header">
          <div class="eligibility-title">
            <span class="elig-badge">학점은행제 지원자격</span>
            <strong class="elig-univ-title">{{ selectedUniv }}</strong>
          </div>
          <div class="eligibility-actions">
            <button v-if="!isEditingEligibility" @click="startEditEligibility" class="btn-edit-elig">
              <Edit3 :size="13" :stroke-width="2" />
              <span>자격 수정</span>
            </button>
            <template v-else>
              <button @click="cancelEditEligibility" class="btn-cancel-sm">취소</button>
              <button @click="saveEligibility" :disabled="isSavingElig" class="btn-save-sm">
                {{ isSavingElig ? '저장 중...' : '저장' }}
              </button>
            </template>
          </div>
        </div>

        <div v-if="!isEditingEligibility" class="eligibility-body">
          <p v-if="eligibilityText" class="elig-text">{{ eligibilityText }}</p>
          <p v-else class="elig-placeholder">
            등록된 학점은행제 지원자격이 없습니다. 우측 <strong>[자격 수정]</strong> 버튼을 눌러 입력해 주세요. (예: 일반지원 학점 80 이상, 기회균등 가능, 농어촌 12년 이상)
          </p>
        </div>
        <div v-else class="eligibility-edit-box">
          <textarea
            v-model="eligibilityDraft"
            rows="2"
            placeholder="예) 일반편입: 80학점 이상 / 학사편입: 140학점 / 기회균등 지원 가능 / 농어촌 12년 이상 이수자 가능"
            class="elig-textarea"
          ></textarea>
        </div>
      </div>

      <!-- 3) 2026 모집학과 테이블 -->
      <div class="quota-section-header">
        <div class="quota-header-left">
          <span class="quota-header-icon"><ClipboardList :size="16" :stroke-width="2.2" /></span>
          <strong class="quota-header-title">{{ selectedUniv }} 2026 모집학과 (정원 선발 단위)</strong>
          <span class="quota-count-badge">{{ filteredDepartments.length }}개 학과</span>
        </div>
        <span class="quota-header-sub">일반 또는 학사 정원이 배정된 학과 목록입니다. (원서 지원 가능)</span>
      </div>

      <div class="table-wrapper">
        <div class="mobile-scroll-hint">← 좌우로 스크롤하여 전체 모집인원 및 지원현황을 확인하세요 →</div>
        <div v-if="isLoadingDepts" class="table-loading-overlay">
          데이터 불러오는 중...
        </div>
        <table class="quota-table">
          <thead>
            <tr>
              <th style="width: 65px; white-space: nowrap;" class="text-center">계열</th>
              <th style="width: 205px;">모집단위 (학과명)</th>
              <th style="width: 72px; white-space: nowrap;" class="text-center">학사 정원</th>
              <th style="width: 72px; white-space: nowrap;" class="text-center">일반 정원</th>
              <th style="width: 65px; white-space: nowrap;" class="text-center">농어촌</th>
              <th style="width: 65px; white-space: nowrap;" class="text-center">특성화</th>
              <th style="min-width: 200px;">지원 명단 (모의고사 성적)</th>
              <th style="min-width: 170px; white-space: nowrap;" class="text-center">지원 인원</th>
              <th style="width: 220px; min-width: 205px;" class="text-center">지난 합격생 이력</th>
            </tr>
          </thead>
          <tbody>
            <template v-for="section in groupedTab1Sections" :key="section.key">
              <!-- 🏛️ 계열(유형2) 통합선발 인라인 행 (해당 계열 소속 단과대학/학과 바로 위 배치) -->
              <tr
                v-if="section.trackGroupRow"
                :class="['tab1-track-group-row', section.tgToneClass, 'has-tg-bar', { 'row-highlight': getCombinedApplicants(section.trackGroupRow).length > 0 }]"
              >
                <td class="text-center font-medium" style="white-space: nowrap;">
                  <span :class="['dept-pill', getDeptPillClass(section.trackGroupRow.dept)]">{{ section.trackGroupRow.dept }}</span>
                </td>
                <td class="font-bold text-dark">
                  <div class="tab1-major-cell is-tg-row">
                    <span class="tab1-tg-badge">계열(유형2)</span>
                    <strong class="tab1-tg-name">{{ section.trackGroupName }}*</strong>
                  </div>
                </td>
                <td class="text-center" :class="{ 'highlight-bac': section.trackGroupRow.bac > 0 && section.trackGroupRow.bac <= 2 }">
                  <span v-if="section.trackGroupRow.bac > 0">{{ section.trackGroupRow.bac }}명</span>
                </td>
                <td class="text-center">
                  <span v-if="section.trackGroupRow.gen > 0">{{ section.trackGroupRow.gen }}명</span>
                </td>
                <td class="text-center" :class="{ 'highlight-rural': section.trackGroupRow.rural > 0 }">
                  <span v-if="section.trackGroupRow.rural > 0">{{ section.trackGroupRow.rural }}명</span>
                </td>
                <td class="text-center" :class="{ 'highlight-spe': section.trackGroupRow.spe > 0 }">
                  <span v-if="section.trackGroupRow.spe > 0">{{ section.trackGroupRow.spe }}명</span>
                </td>
                <td>
                  <div v-if="getCombinedApplicants(section.trackGroupRow).length === 0" class="empty-applicant">-</div>
                  <div v-else class="applicant-tag-list">
                    <div
                      v-for="app in getCombinedApplicants(section.trackGroupRow)"
                      :key="app.app_id"
                      class="student-tag"
                    >
                      <span :class="['tag-type', getTagTypeClass(app.type)]">{{ app.type }}</span>
                      <span class="tag-name">{{ app.student_name }}</span>
                      <span class="tag-score">
                        <template v-if="app.eng && app.eng !== '-'">영{{ app.eng }}</template>
                        <template v-if="app.eng && app.eng !== '-' && app.math && app.math !== '-' && Number(app.math) > 0"> / </template>
                        <template v-if="app.math && app.math !== '-' && Number(app.math) > 0">수{{ app.math }}</template>
                        <template v-if="(!app.eng || app.eng === '-') && (!app.math || app.math === '-' || Number(app.math) <= 0)">-</template>
                      </span>
                    </div>
                  </div>
                </td>
                <td class="text-center" style="white-space: nowrap;">
                  <div v-if="getCombinedApplicants(section.trackGroupRow).length > 0" class="count-summary-cell">
                    <span class="total-app-badge">총 {{ getCombinedApplicants(section.trackGroupRow).length }}명</span>
                    <span class="sub-app-detail">
                      (학사 {{ getBacCount(section.trackGroupRow) }} / 일반 {{ getGenCount(section.trackGroupRow) }}<template v-if="getSpeCount(section.trackGroupRow) > 0"> / 특성화 {{ getSpeCount(section.trackGroupRow) }}</template><template v-if="getRuralCount(section.trackGroupRow) > 0"> / 농어촌 {{ getRuralCount(section.trackGroupRow) }}</template>)
                    </span>
                  </div>
                  <span v-else class="zero-app-text">0명</span>
                </td>
                <td class="text-center">
                  <div v-if="!section.trackGroupRow.past_admissions || section.trackGroupRow.past_admissions.length === 0" class="empty-applicant">-</div>
                  <div v-else class="past-tag-container">
                    <div class="past-tag-grid">
                      <div
                        v-for="(past, pIdx) in section.trackGroupRow.past_admissions"
                        :key="pIdx"
                        class="past-student-tag"
                      >
                        <span class="tag-year">{{ String(past.year).slice(-2) }}'</span>
                        <span :class="['tag-type', getTagTypeClass(past.type)]">{{ past.type }}</span>
                        <span class="tag-name">{{ past.student_name }}</span>
                        <span class="tag-score">
                          <template v-if="past.eng && past.eng !== '-'">영{{ past.eng }}</template>
                          <template v-if="past.eng && past.eng !== '-' && past.math && past.math !== '-' && Number(past.math) > 0"> / </template>
                          <template v-if="past.math && past.math !== '-' && Number(past.math) > 0">수{{ past.math }}</template>
                          <template v-if="(!past.eng || past.eng === '-') && (!past.math || past.math === '-' || Number(past.math) <= 0)">-</template>
                        </span>
                      </div>
                    </div>
                  </div>
                </td>
              </tr>

              <template v-for="group in section.colleges" :key="group.collegeName">
                <!-- 🏛️ 경기대학교 단과대(학부) 학사 통합 헤더 행: 9개 컬럼과 수직 정렬 (학사 정원/지원 명단/지원 인원 칸 맞춤) -->
                <tr
                  v-if="group.college && isKyonggiColGroup(selectedUniv, group.college, group)"
                  :class="['tab1-college-group-row', 'is-kyonggi-col-row', section.tgToneClass, { 'has-tg-bar': !!section.trackGroupName }]"
                >
                  <td colspan="2">
                    <div class="tab1-col-left is-kyonggi">
                      <span class="tab1-col-icon"><Building2 :size="13" :stroke-width="2.2" /></span>
                      <strong class="tab1-col-name">{{ group.college }}</strong>
                      <span class="tab1-col-count">{{ group.items.length }}개 학과</span>
                    </div>
                  </td>
                  <td class="text-center highlight-bac">
                    <span
                      class="badge-tab1-group-bac kyonggi-col-bac"
                      :title="`${group.college} 학사 ${group.bachelor_group_quota}명 (학부 단위 선발)`"
                    >학사 {{ group.bachelor_group_quota }}명</span>
                  </td>
                  <td></td>
                  <td></td>
                  <td></td>
                  <td>
                    <div v-if="!group.college_applicants || group.college_applicants.length === 0" class="empty-applicant">-</div>
                    <div v-else class="applicant-tag-list">
                      <div
                        v-for="app in group.college_applicants"
                        :key="app.app_id"
                        class="student-tag"
                      >
                        <span :class="['tag-type', getTagTypeClass(app.type)]">{{ app.type }}</span>
                        <span class="tag-name">{{ app.student_name }}</span>
                        <span class="tag-score">
                          <template v-if="app.eng && app.eng !== '-'">영{{ app.eng }}</template>
                          <template v-if="app.eng && app.eng !== '-' && app.math && app.math !== '-' && Number(app.math) > 0"> / </template>
                          <template v-if="app.math && app.math !== '-' && Number(app.math) > 0">수{{ app.math }}</template>
                          <template v-if="(!app.eng || app.eng === '-') && (!app.math || app.math === '-' || Number(app.math) <= 0)">-</template>
                        </span>
                      </div>
                    </div>
                  </td>
                  <td class="text-center" style="white-space: nowrap;">
                    <div v-if="group.college_applicants && group.college_applicants.length > 0" class="count-summary-cell">
                      <span class="total-app-badge">총 {{ group.college_applicants.length }}명</span>
                      <span class="sub-app-detail">
                        (학사 {{ group.college_applicants.filter(a => a.type === '학사').length }} / 일반 {{ group.college_applicants.filter(a => a.type === '일반').length }})
                      </span>
                    </div>
                    <span v-else class="zero-app-text">0명</span>
                  </td>
                  <td class="text-center">
                    <div v-if="!group.college_past_admissions || group.college_past_admissions.length === 0" class="empty-applicant">-</div>
                    <div v-else class="past-tag-container">
                      <div class="past-tag-grid">
                        <div
                          v-for="(past, pIdx) in group.college_past_admissions"
                          :key="pIdx"
                          class="past-student-tag"
                        >
                          <span class="tag-year">{{ String(past.year).slice(-2) }}'</span>
                          <span :class="['tag-type', getTagTypeClass(past.type)]">{{ past.type }}</span>
                          <span class="tag-name">{{ past.student_name }}</span>
                          <span class="tag-score">
                            <template v-if="past.eng && past.eng !== '-'">영{{ past.eng }}</template>
                            <template v-if="past.eng && past.eng !== '-' && past.math && past.math !== '-' && Number(past.math) > 0"> / </template>
                            <template v-if="past.math && past.math !== '-' && Number(past.math) > 0">수{{ past.math }}</template>
                            <template v-if="(!past.eng || past.eng === '-') && (!past.math || past.math === '-' || Number(past.math) <= 0)">-</template>
                          </span>
                        </div>
                      </div>
                    </div>
                  </td>
                </tr>

                <!-- 🏛️ 단과대학/계열 그룹핑 헤더 행 (단과대 구분이 있는 타 대학) -->
                <tr
                  v-else-if="group.college"
                  :class="['tab1-college-group-row', section.tgToneClass, { 'has-tg-bar': !!section.trackGroupName }]"
                >
                  <td colspan="9">
                    <div class="tab1-college-header-content">
                      <div class="tab1-col-left">
                        <span class="tab1-col-icon"><Building2 :size="13" :stroke-width="2.2" /></span>
                        <strong class="tab1-col-name">{{ group.college }}</strong>
                        <span class="tab1-col-count">{{ group.items.length }}개 학과</span>
                        <span
                          v-for="tgNote in (group.trackGroupNotes || [])"
                          :key="tgNote"
                          class="tab1-col-tg-note"
                        >
                          {{ tgNote }}
                        </span>
                      </div>
                      <div
                        v-if="group.bachelor_group_quota > 0 || group.general_group_quota > 0 || group.specialized_quota > 0 || group.rural_quota > 0 || (group.college_applicants && group.college_applicants.length > 0) || (group.college_past_admissions && group.college_past_admissions.length > 0)"
                        class="tab1-col-right"
                      >
                        <span
                          v-if="group.bachelor_group_quota > 0"
                          class="tab1-group-quota-badge bac"
                          :title="`${group.college} 학사 계열통합 ${group.bachelor_group_quota}명 선발`"
                        >
                          <GraduationCap :size="12" />
                          학사 계열통합 <strong>{{ group.bachelor_group_quota }}명</strong>
                        </span>
                        <span v-if="group.general_group_quota > 0" class="tab1-group-quota-badge gen" :title="`${group.college} 일반 광역/통합 ${group.general_group_quota}명 선발`">
                          일반 광역선발 <strong>{{ group.general_group_quota }}명</strong>
                        </span>
                        <span v-if="group.specialized_quota > 0" class="tab1-group-quota-badge spe" :title="`${group.college} 특성화고교 ${group.specialized_quota}명 선발`">
                          특성화 <strong>{{ group.specialized_quota }}명</strong>
                        </span>
                        <span v-if="group.rural_quota > 0" class="tab1-group-quota-badge rural" :title="`${group.college} 농어촌학생 ${group.rural_quota}명 선발`">
                          농어촌 <strong>{{ group.rural_quota }}명</strong>
                        </span>
                        <!-- 단과대 전체 단위로 접수된 지원자 표시 (예: 항공대 공과대학 지원생) -->
                        <div
                          v-if="group.college_applicants && group.college_applicants.length > 0"
                          class="tab1-col-apps-wrap"
                        >
                          <span class="tab1-col-apps-label">단과대 지원:</span>
                          <div class="applicant-tag-list inline">
                            <div
                              v-for="app in group.college_applicants"
                              :key="app.app_id"
                              class="student-tag"
                            >
                              <span :class="['tag-type', getTagTypeClass(app.type)]">{{ app.type }}</span>
                              <span class="tag-name">{{ app.student_name }}</span>
                              <span class="tag-score">
                                <template v-if="app.eng && app.eng !== '-'">영{{ app.eng }}</template>
                                <template v-if="app.eng && app.eng !== '-' && app.math && app.math !== '-' && Number(app.math) > 0"> / </template>
                                <template v-if="app.math && app.math !== '-' && Number(app.math) > 0">수{{ app.math }}</template>
                                <template v-if="(!app.eng || app.eng === '-') && (!app.math || app.math === '-' || Number(app.math) <= 0)">-</template>
                              </span>
                            </div>
                          </div>
                        </div>

                        <!-- 단과대 전체 단위 과거 합격생 표시 (예: 항공대 공과대학 합격생들) -->
                        <div v-if="group.college_past_admissions && group.college_past_admissions.length > 0" class="tab1-col-past-wrap">
                          <span class="tab1-col-past-label">단과대 과거합격 ({{ group.college_past_admissions.length }}명):</span>
                          <div class="past-tag-list inline">
                            <div
                              v-for="(past, pIdx) in group.college_past_admissions"
                              :key="pIdx"
                              class="past-student-tag"
                            >
                              <span class="tag-year">{{ String(past.year).slice(-2) }}'</span>
                              <span :class="['tag-type', getTagTypeClass(past.type)]">{{ past.type }}</span>
                              <span class="tag-name">{{ past.student_name }}</span>
                              <span class="tag-score">
                                <template v-if="past.eng && past.eng !== '-'">영{{ past.eng }}</template>
                                <template v-if="past.eng && past.eng !== '-' && past.math && past.math !== '-' && Number(past.math) > 0"> / </template>
                                <template v-if="past.math && past.math !== '-' && Number(past.math) > 0">수{{ past.math }}</template>
                                <template v-if="(!past.eng || past.eng === '-') && (!past.math || past.math === '-' || Number(past.math) <= 0)">-</template>
                              </span>
                            </div>
                          </div>
                        </div>
                      </div>
                    </div>
                  </td>
                </tr>

                <tr
                  v-for="dept in group.items"
                  :key="dept.id"
                  :class="[
                    section.tgToneClass,
                    {
                      'row-highlight': getCombinedApplicants(dept).length > 0,
                      'has-tg-bar': section.trackGroupName && dept.track_group === section.trackGroupName,
                      'has-tg-bar-excluded': section.trackGroupName && !dept.track_group
                    }
                  ]"
                >
                  <td class="text-center font-medium" style="white-space: nowrap;">
                    <span :class="['dept-pill', getDeptPillClass(dept.dept)]">{{ dept.dept }}</span>
                  </td>
                  <td class="font-bold text-dark">
                    <div class="tab1-major-cell">
                      <span>{{ dept.major }}</span>
                      <span
                        v-if="getKauIntegratedSubMajors(dept.univ, dept.major)"
                        class="tab1-sub-tag"
                        title="단과대학 통합선발 모집단위 (입학 후 전공 선택)"
                      >단과대 통합</span>
                      <span
                        v-if="dept.sub_group"
                        class="tab1-sub-tag"
                        :title="`${dept.sub_group} 내 통합 모집 (정원 합산 1회)`"
                      >학부통합</span>
                      <span
                        v-if="dept.track_group && !dept.gen && !dept.bac && !dept.rural && !dept.spe"
                        class="tab1-track-only-tag"
                        :title="`${dept.track_group}(유형2) 통합선발 전용 학과`"
                      >{{ dept.track_group }} 전용</span>
                      <span
                        v-if="section.trackGroupName && !dept.track_group"
                        class="tab1-tg-excluded-tag"
                        :title="`${section.trackGroupName}(유형2) 통합선발 미포함 (개별전형만 선발)`"
                      >개별선발(계열제외)</span>
                    </div>
                    <div
                      v-if="getKauIntegratedSubMajors(dept.univ, dept.major)"
                      class="tab1-kau-submajors"
                    >
                      {{ getKauIntegratedSubMajors(dept.univ, dept.major) }}
                    </div>
                  </td>
                  <td class="text-center" :class="{ 'highlight-bac': (dept.bac > 0 && dept.bac <= 2) || (!isKyonggiCollegeBacSubMajor(dept) && dept.is_bachelor_group) }">
                    <template v-if="dept.bac > 0">
                      <div>{{ dept.bac }}명</div>
                      <div
                        v-if="dept.track_group && dept.bachelor_group_quota > 0"
                        class="tab1-group-subline"
                        :title="`${dept.track_group}(유형2) 학사 통합선발 ${dept.bachelor_group_quota}명 병행`"
                      >+{{ dept.track_group }} {{ dept.bachelor_group_quota }}</div>
                    </template>
                    <template v-else-if="!isKyonggiCollegeBacSubMajor(dept) && (dept.is_bachelor_group || (dept.bachelor_group_quota > 0))">
                      <span class="badge-tab1-group-bac" :title="`${dept.track_group || dept.college || '단과대'} 학사 통합 ${dept.bachelor_group_quota}명 선발`">
                        {{ dept.track_group ? `계열 ${dept.bachelor_group_quota}명` : `통합 ${dept.bachelor_group_quota}명` }}
                      </span>
                      <div v-if="dept.track_group" class="tab1-group-subline">{{ dept.track_group }}</div>
                    </template>
                    <template v-else></template>
                  </td>
                  <td class="text-center">
                    <template v-if="dept.gen > 0">
                      <div>{{ dept.gen }}명</div>
                      <div
                        v-if="dept.track_group && dept.general_group_quota > 0"
                        class="tab1-group-subline"
                        :title="`${dept.track_group}(유형2) 일반 통합선발 ${dept.general_group_quota}명 병행`"
                      >+{{ dept.track_group }} {{ dept.general_group_quota }}</div>
                    </template>
                    <template v-else-if="dept.is_general_group || (dept.general_group_quota > 0)">
                      <span class="badge-tab1-group-gen" :title="`${dept.track_group || dept.college || '계열'} 일반 광역/통합 ${dept.general_group_quota}명 선발`">
                        {{ dept.track_group ? `계열 ${dept.general_group_quota}명` : `통합 ${dept.general_group_quota}명` }}
                      </span>
                      <div v-if="dept.track_group" class="tab1-group-subline">{{ dept.track_group }}</div>
                    </template>
                    <template v-else></template>
                  </td>
                  <td class="text-center" :class="{ 'highlight-rural': dept.rural > 0 || dept.rural_group_quota > 0 }">
                    <template v-if="dept.rural > 0">
                      <div>{{ dept.rural }}명</div>
                      <div
                        v-if="dept.track_group && dept.rural_group_quota > 0"
                        class="tab1-group-subline"
                        :title="`${dept.track_group}(유형2) 농어촌 통합선발 ${dept.rural_group_quota}명 병행`"
                      >+계열 {{ dept.rural_group_quota }}</div>
                    </template>
                    <template v-else-if="dept.rural_group_quota > 0">
                      <span class="badge-tab1-group-rural" :title="`${dept.track_group || '계열'} 농어촌 통합 ${dept.rural_group_quota}명`">
                        계열 {{ dept.rural_group_quota }}명
                      </span>
                    </template>
                  </td>
                  <td class="text-center" :class="{ 'highlight-spe': dept.spe > 0 || dept.specialized_group_quota > 0 }">
                    <template v-if="dept.spe > 0">
                      <div>{{ dept.spe }}명</div>
                      <div
                        v-if="dept.track_group && dept.specialized_group_quota > 0"
                        class="tab1-group-subline"
                        :title="`${dept.track_group}(유형2) 특성화 통합선발 ${dept.specialized_group_quota}명 병행`"
                      >+계열 {{ dept.specialized_group_quota }}</div>
                    </template>
                    <template v-else-if="dept.specialized_group_quota > 0">
                      <span class="badge-tab1-group-spe" :title="`${dept.track_group || '계열'} 특성화 통합 ${dept.specialized_group_quota}명`">
                        계열 {{ dept.specialized_group_quota }}명
                      </span>
                    </template>
                  </td>
                <td>
                  <div v-if="getCombinedApplicants(dept).length === 0" class="empty-applicant">
                    -
                  </div>
                  <div v-else class="applicant-tag-list">
                    <div
                      v-for="app in getCombinedApplicants(dept)"
                      :key="`${app.app_id}-${app.is_sub_group ? 'sg' : 'd'}`"
                      class="student-tag"
                    >
                      <span :class="['tag-type', getTagTypeClass(app.type)]">
                        {{ app.type }}
                      </span>
                      <span class="tag-name">{{ app.student_name }}</span>
                      <span v-if="app.is_sub_group" class="tag-subgroup-note" :title="`${app.sub_group} 학부 단위 지원`">학부</span>
                      <span class="tag-score">
                        <template v-if="app.eng && app.eng !== '-'">영{{ app.eng }}</template>
                        <template v-if="app.eng && app.eng !== '-' && app.math && app.math !== '-' && Number(app.math) > 0"> / </template>
                        <template v-if="app.math && app.math !== '-' && Number(app.math) > 0">수{{ app.math }}</template>
                        <template v-if="(!app.eng || app.eng === '-') && (!app.math || app.math === '-' || Number(app.math) <= 0)">-</template>
                      </span>
                    </div>
                  </div>
                </td>
                <td class="text-center" style="white-space: nowrap;">
                  <div v-if="getCombinedApplicants(dept).length > 0" class="count-summary-cell">
                    <span class="total-app-badge">총 {{ getCombinedApplicants(dept).length }}명</span>
                    <span class="sub-app-detail">
                      (학사 {{ getBacCount(dept) }} / 일반 {{ getGenCount(dept) }}<template v-if="getSpeCount(dept) > 0"> / 특성화 {{ getSpeCount(dept) }}</template><template v-if="getRuralCount(dept) > 0"> / 농어촌 {{ getRuralCount(dept) }}</template>)
                    </span>
                  </div>
                  <span v-else class="zero-app-text">0명</span>
                </td>
                <td class="text-center">
                  <div v-if="!dept.past_admissions || dept.past_admissions.length === 0" class="empty-applicant">
                    -
                  </div>
                  <div v-else class="past-tag-container">
                    <div class="past-tag-grid">
                      <div
                        v-for="(past, pIdx) in dept.past_admissions"
                        :key="pIdx"
                        class="past-student-tag"
                      >
                        <span class="tag-year">{{ String(past.year).slice(-2) }}'</span>
                        <span :class="['tag-type', getTagTypeClass(past.type)]">
                          {{ past.type }}
                        </span>
                        <span class="tag-name">{{ past.student_name }}</span>
                        <span class="tag-score">
                          <template v-if="past.eng && past.eng !== '-'">영{{ past.eng }}</template>
                          <template v-if="past.eng && past.eng !== '-' && past.math && past.math !== '-' && Number(past.math) > 0"> / </template>
                          <template v-if="past.math && past.math !== '-' && Number(past.math) > 0">수{{ past.math }}</template>
                          <template v-if="(!past.eng || past.eng === '-') && (!past.math || past.math === '-' || Number(past.math) <= 0)">-</template>
                        </span>
                      </div>
                    </div>
                  </div>
                </td>
                </tr>
              </template>
            </template>
          </tbody>
        </table>
      </div>

      <!-- 🏛️ [신규] 현행 미모집 / 개편 과거 학과 (과거 합격생 이력 별도 접이식 테이블) -->
      <div v-if="closedDepartments.length > 0" class="closed-depts-accordion">
        <button
          type="button"
          class="closed-depts-toggle-header"
          @click="isClosedTab1Open = !isClosedTab1Open"
        >
          <div class="toggle-left">
            <span class="icon"><Archive :size="16" :stroke-width="2" /></span>
            <span class="title">현행 미선발 / 개편 과거 학과 (과거 합격생 이력)</span>
            <span class="badge">{{ closedDepartments.length }}개 학과</span>
          </div>
          <div class="toggle-right">
            <span class="hint">{{ isClosedTab1Open ? '접기' : '과거 합격생 이력 펼치기' }}</span>
            <span class="arrow">{{ isClosedTab1Open ? '▲' : '▼' }}</span>
          </div>
        </button>

        <div v-if="isClosedTab1Open" class="closed-depts-body">
          <div class="closed-banner">
            <span class="info-icon"><Info :size="15" :stroke-width="2" /></span>
            <span>
              현행 모집요강에서 분리·통합되거나 미선발된 과거 학과들입니다.
              현행 모집단위와 분리되어 관리되며, 과거 합격생 성적 참고용으로 제공됩니다. (정원 없음 / 원서 접수 불가)
            </span>
          </div>

          <div class="table-wrapper closed-table-wrapper">
            <table class="quota-table closed-quota-table">
              <thead>
                <tr>
                  <th style="width: 65px;" class="text-center">계열</th>
                  <th style="width: 220px;">과거 모집단위 (학과명)</th>
                  <th style="width: 90px;" class="text-center">모집 상태</th>
                  <th style="min-width: 440px;" class="text-center">지난 합격생 이력 (합격년도 / 전형 / 성적)</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="dept in closedDepartments" :key="dept.id" class="closed-row">
                  <td class="text-center font-medium" style="white-space: nowrap;">
                    <span :class="['dept-pill', getDeptPillClass(dept.dept)]">{{ dept.dept }}</span>
                  </td>
                  <td>
                    <strong class="closed-major-title">{{ dept.major }}</strong>
                    <span class="closed-status-pill">현행 미선발</span>
                  </td>
                  <td class="text-center text-muted">선발 없음</td>
                  <td class="text-center">
                    <div v-if="!dept.past_admissions || dept.past_admissions.length === 0" class="empty-applicant">-</div>
                    <div v-else class="past-tag-container">
                      <div class="past-tag-grid">
                        <div
                          v-for="(past, pIdx) in dept.past_admissions"
                          :key="pIdx"
                          class="past-student-tag"
                        >
                          <span class="tag-year">{{ String(past.year).slice(-2) }}'</span>
                          <span :class="['tag-type', getTagTypeClass(past.type)]">
                            {{ past.type }}
                          </span>
                          <span class="tag-name">{{ past.student_name }}</span>
                          <span class="tag-score">
                            <template v-if="past.eng && past.eng !== '-'">영{{ past.eng }}</template>
                            <template v-if="past.eng && past.eng !== '-' && past.math && past.math !== '-' && Number(past.math) > 0"> / </template>
                            <template v-if="past.math && past.math !== '-' && Number(past.math) > 0">수{{ past.math }}</template>
                            <template v-if="(!past.eng || past.eng === '-') && (!past.math || past.math === '-' || Number(past.math) <= 0)">-</template>
                          </span>
                        </div>
                      </div>
                    </div>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>

    <!-- ================================================================= -->
    <!-- 탭 2: 학생별 지원 현황 및 빠른 담기 -->
    <!-- ================================================================= -->
    <div v-show="currentTab === 'student'" class="content-section">
      <div class="student-quick-bar">
        <div class="student-bar-top">
          <div class="student-nav-group">
            <select v-model="selectedStudent" @change="onSelectStudentChange" class="select-box student-select">
              <option v-for="s in (filteredStudentList.length ? filteredStudentList : studentList)" :key="s" :value="s">{{ s }}</option>
            </select>

            <div class="student-track-switch" role="group" aria-label="학생 지원 구분 전환">
              <button
                type="button"
                :class="['track-seg-btn', { active: studentProfile.track === '학사', 'is-bac': studentProfile.track === '학사' }]"
                @click="openTrackSwitchModal('학사')"
                :title="studentProfile.track === '학사' ? '현재 학사편입' : '학사편입으로 일괄 전환 (원서·배치표·현황판 동기화)'"
              >
                학사
              </button>
              <button
                type="button"
                :class="['track-seg-btn', { active: studentProfile.track === '일반', 'is-gen': studentProfile.track === '일반' }]"
                @click="openTrackSwitchModal('일반')"
                :title="studentProfile.track === '일반' ? '현재 일반편입' : '일반편입으로 일괄 전환 (원서·배치표·현황판 동기화)'"
              >
                일반
              </button>
            </div>
          </div>

          <div class="student-search-wrap">
            <input
              v-model="studentSearch"
              type="text"
              placeholder="학생 이름 빠른 검색..."
              class="quick-input"
              @keydown.enter="selectFirstMatchingStudent"
            />
            <button v-if="studentSearch" @click="studentSearch = ''" class="input-clear-btn">✕</button>
          </div>

          <div class="student-bar-right-badges">
            <span v-if="trackSwitchFeedback" class="track-switch-feedback-pill">
              {{ trackSwitchFeedback }}
            </span>
            <span class="stat-badge count">담긴 원서: {{ studentApplications.length }}개교</span>
          </div>
        </div>

        <!-- 🌟 선택된 학생 1월~10월 컴팩트 인라인 스코어보드 -->
        <div v-if="studentScoreData" class="student-score-strip">
          <div class="score-summary-col">
            <div class="summary-top">
              <span :class="['dept-badge-pill', studentScoreData.is_natural ? 'natural' : 'humanities']">
                {{ studentScoreData.is_natural ? '자연계열 (영+수)' : '인문계열 (영어)' }}
              </span>
              <span class="test-cnt-badge">응시 {{ studentScoreData.summary.test_count }}회</span>
            </div>
            <div class="summary-values">
              <div class="val-item">
                <span class="val-label">평균</span>
                <span class="val-score eng">영 {{ studentScoreData.summary.avg_eng !== null ? studentScoreData.summary.avg_eng : '-' }}</span>
                <span v-if="studentScoreData.is_natural" class="val-score math">수 {{ studentScoreData.summary.avg_math !== null ? studentScoreData.summary.avg_math : '-' }}</span>
              </div>
              <div class="val-item">
                <span class="val-label">최고</span>
                <span class="val-score max-eng">영 {{ studentScoreData.summary.max_eng !== null ? studentScoreData.summary.max_eng : '-' }}</span>
                <span v-if="studentScoreData.is_natural" class="val-score max-math">수 {{ studentScoreData.summary.max_math !== null ? studentScoreData.summary.max_math : '-' }}</span>
              </div>
            </div>
          </div>

          <div class="monthly-grid-wrapper">
            <div
              class="monthly-grid"
              :style="{ gridTemplateColumns: `repeat(${studentScoreData.monthly_scores?.length || 11}, minmax(44px, 1fr))` }"
            >
              <div
                v-for="item in studentScoreData.monthly_scores"
                :key="item.month"
                :class="['month-col', {
                  'has-score': item.eng !== null || item.math !== null,
                  'is-latest': item.month === studentScoreData.summary.latest_month
                }]"
              >
                <div class="month-header">
                  <span>{{ item.month }}월</span>
                  <span v-if="item.month === studentScoreData.summary.latest_month" class="latest-dot" title="최근 응시">●</span>
                </div>
                <div class="score-cell eng-cell" :title="`영어 ${item.eng !== null ? item.eng : '미응시'}`">
                  <span class="subj-sub">영</span>
                  <span class="score-num">{{ item.eng !== null ? item.eng : '-' }}</span>
                </div>
                <div
                  v-if="studentScoreData.is_natural"
                  class="score-cell math-cell"
                  :title="`수학 ${item.math !== null ? item.math : '미응시'}`"
                >
                  <span class="subj-sub">수</span>
                  <span class="score-num">{{ item.math !== null ? item.math : '-' }}</span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- 📅 주간 원서접수 마감 캘린더 (월말평가 점수 ↔ 대학·학과 통합 검색 사이) -->
      <div v-if="selectedStudent" class="weekly-deadline-calendar-card">
        <div class="wdc-header">
          <div class="wdc-title-group">
            <span class="wdc-icon-wrap">
              <Calendar :size="15" :stroke-width="2.1" />
            </span>
            <h3 class="wdc-title">
              {{ calendarEventType === 'apply' ? '주간 원서접수 캘린더' : '주간 서류제출 캘린더' }}
            </h3>
            <span class="wdc-range-badge">{{ weeklyCalendarData.weekRangeText }}</span>
            <span v-if="weeklyCalendarData.todayClosingCount > 0" class="wdc-urgent-pill">
              오늘 마감 {{ weeklyCalendarData.todayClosingCount }}개교
            </span>
            <span v-else-if="weeklyCalendarData.bars.length > 0" class="wdc-count-pill">
              {{ weeklyCalendarData.bars.length }}건
            </span>
          </div>

          <div class="wdc-controls">
            <div class="wdc-seg-group" role="group" aria-label="캘린더 일정 구분">
              <button
                type="button"
                :class="['wdc-seg-btn', { active: calendarEventType === 'apply' }]"
                @click="calendarEventType = 'apply'"
              >원서접수</button>
              <button
                type="button"
                :class="['wdc-seg-btn', { active: calendarEventType === 'doc' }]"
                @click="calendarEventType = 'doc'"
              >서류제출</button>
            </div>

            <div class="wdc-seg-group" role="group" aria-label="대학 표시 범위">
              <button
                type="button"
                :class="['wdc-seg-btn', { active: calendarScope === 'all' }]"
                @click="calendarScope = 'all'"
              >전체 {{ weeklyCalendarData.totalInWeekCount }}</button>
              <button
                type="button"
                :class="['wdc-seg-btn', { active: calendarScope === 'applied' }]"
                @click="calendarScope = 'applied'"
                :title="`${selectedStudent} 학생이 담은 대학 일정만 보기`"
              >지원 {{ weeklyCalendarData.appliedInWeekCount }}</button>
            </div>

            <div class="wdc-week-nav">
              <button
                type="button"
                class="wdc-nav-btn"
                @click="calendarWeekOffset--"
                title="이전 주"
                aria-label="이전 주"
              >
                <ChevronLeft :size="14" :stroke-width="2.2" />
              </button>
              <button
                type="button"
                :class="['wdc-today-btn', { active: calendarWeekOffset === 0 }]"
                @click="calendarWeekOffset = 0"
              >이번주</button>
              <button
                type="button"
                class="wdc-nav-btn"
                @click="calendarWeekOffset++"
                title="다음 주"
                aria-label="다음 주"
              >
                <ChevronRight :size="14" :stroke-width="2.2" />
              </button>
            </div>

            <button
              type="button"
              class="wdc-collapse-btn"
              @click="isCalendarCollapsed = !isCalendarCollapsed"
              :title="isCalendarCollapsed ? '캘린더 펼치기' : '캘린더 접기'"
            >
              <span>{{ isCalendarCollapsed ? '펼치기' : '접기' }}</span>
              <ChevronDown
                :size="13"
                :stroke-width="2.2"
                :style="{ transform: isCalendarCollapsed ? 'rotate(0deg)' : 'rotate(180deg)', transition: 'transform 0.15s ease' }"
              />
            </button>
          </div>
        </div>

        <div v-if="!isCalendarCollapsed" class="wdc-grid-scroll">
          <div class="wdc-grid-board">
            <!-- 요일 & 날짜 7열 헤더 -->
            <div class="wdc-days-header">
              <div
                v-for="day in weeklyCalendarData.weekDays"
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
            <div v-if="weeklyCalendarData.bars.length === 0" class="wdc-empty-week">
              {{
                calendarScope === 'applied'
                  ? `${selectedStudent} 학생이 담은 대학의 ${calendarEventType === 'apply' ? '원서접수' : '서류제출'} 일정이 이 주에 없습니다.`
                  : `이 주에 예정된 ${calendarEventType === 'apply' ? '원서접수' : '서류제출'} 일정이 없습니다.`
              }}
            </div>
            <div v-else class="wdc-bars-stage">
              <div class="wdc-bg-cols" aria-hidden="true">
                <div
                  v-for="day in weeklyCalendarData.weekDays"
                  :key="`bg-${day.key}`"
                  :class="['wdc-bg-col', { 'is-today': day.isToday, 'is-weekend': day.isSunday || day.isSaturday }]"
                ></div>
              </div>

              <div class="wdc-bars-grid">
                <button
                  v-for="(bar, idx) in weeklyCalendarData.bars"
                  :key="bar.key"
                  type="button"
                  :class="['wdc-event-bar', bar.colorTone, `is-${bar.status}`, {
                    'cont-left': bar.continuesLeft,
                    'cont-right': bar.continuesRight,
                    'is-clickable': !!bar.targetFormUniv
                  }]"
                  :style="{ gridColumn: `${bar.startCol} / span ${bar.span}`, gridRow: idx + 1 }"
                  :title="bar.tooltip"
                  @click="handleCalendarBarClick(bar)"
                >
                  <span v-if="bar.continuesLeft" class="wdc-cont-arrow" aria-hidden="true">‹</span>
                  <span v-if="bar.isApplied" class="wdc-applied-chip" title="현재 학생 지원 대학">
                    <Check :size="10" :stroke-width="3" />
                    <span>지원</span>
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
      </div>

      <!-- 🔍 [신규] 전체 대학 학과 통합 검색 카드 (월말평가 점수 스트립 바로 밑에 독립 배치) -->
      <div class="global-major-search-card">
        <div class="global-search-bar-row">
          <div class="global-search-input-box">
            <span class="search-input-icon"><Search :size="15" :stroke-width="2" /></span>
            <input
              v-model="globalKeyword"
              type="text"
              placeholder="전체 대학 학과 검색 (예: 기계, 컴퓨터, 경영, 전자, 간호...)"
              class="global-search-input"
              @input="onGlobalKeywordInput"
              @keydown.enter="triggerGlobalSearch"
            />
            <button
              v-if="globalKeyword"
              @click="globalKeyword = ''; globalSearchResults = [];"
              class="input-clear-btn"
            >✕</button>
          </div>

          <div class="global-dept-filters">
            <button
              type="button"
              :class="['dept-filter-btn', { active: globalDeptFilter === 'ALL' }]"
              @click="setGlobalDeptFilter('ALL')"
            >전체</button>
            <button
              type="button"
              :class="['dept-filter-btn', { active: globalDeptFilter === '자연' }]"
              @click="setGlobalDeptFilter('자연')"
            >자연계열</button>
            <button
              type="button"
              :class="['dept-filter-btn', { active: globalDeptFilter === '인문' }]"
              @click="setGlobalDeptFilter('인문')"
            >인문계열</button>
          </div>

          <span v-if="globalKeyword.trim() && !isSearchingGlobal" class="global-results-counter">
            검색 결과 <strong>{{ filteredGlobalMajors.length }}</strong>개
          </span>
        </div>

        <!-- 검색 결과 패널 (검색어가 입력되었을 때만 펼쳐짐) -->
        <div v-if="globalKeyword.trim()" class="global-search-results-panel">
          <div v-if="isSearchingGlobal" class="global-search-loading">
            <span class="spinner"></span>
            <span>전체 대학에서 '{{ globalKeyword }}' 학과를 검색하고 있습니다...</span>
          </div>

          <div v-else-if="filteredGlobalMajors.length === 0" class="global-search-empty">
            '{{ globalKeyword }}' 단어가 포함된 2026학년도 대학 및 학과가 없습니다.
          </div>

          <div v-else class="global-search-results-list">
            <div
              v-for="d in filteredGlobalMajors"
              :key="`global-${d.univ}-${d.id}`"
              :class="['global-result-row', { selected: isMajorApplied(d.univ, d.major) }]"
              @click="handleMajorRowClick(d)"
            >
              <div class="result-left">
                <span class="result-univ-tag">{{ d.univ }}</span>
                <span :class="['dept-pill', getDeptPillClass(d.dept)]">{{ d.dept }}</span>
                <strong class="result-major-title" :title="getKauIntegratedSubMajors(d.univ, d.major) || d.major">{{ d.major }}</strong>
                <span
                  v-if="getKauIntegratedSubMajors(d.univ, d.major)"
                  class="sub-group-chip"
                  :title="`${d.major} 통합 모집: ${getKauIntegratedSubMajors(d.univ, d.major)}`"
                >단과대 통합</span>
                <span
                  v-if="d.sub_group"
                  class="sub-group-chip"
                  :title="`${d.sub_group} 내 통합 모집`"
                >학부통합</span>
                <span
                  v-if="d.track_group && !d.gen && !d.bac && !d.rural && !d.spe"
                  class="track-only-chip"
                  :title="`${d.track_group}(유형2) 통합선발 전용 학과`"
                >계열전용</span>
                <span
                  v-if="stealthPlacementMode === 2 && getPlacementRank(d.univ, d.major, d.dept, placementApplyType)"
                  class="placement-rank-pill"
                  :title="getPlacementTooltip(getPlacementRank(d.univ, d.major, d.dept, placementApplyType))"
                >
                  {{ getPlacementRank(d.univ, d.major, d.dept, placementApplyType).rank_order }}위
                </span>
              </div>

              <div class="result-right">
                <div class="quota-tag-group">
                  <span
                    v-if="d.gen > 0 && d.track_group && d.general_group_quota > 0"
                    :class="['quota-pill', 'gen', 'has-dual', { active: getAppliedMajorType(d.univ, d.major) === '일반' }]"
                    :title="`개별 일반 ${d.gen}명 + ${d.track_group}(유형2) 통합 ${d.general_group_quota}명`"
                    @click.stop="applyWithSpecificType(d, '일반')"
                  >
                    <span class="q-main">일반 <strong class="num">{{ d.gen }}</strong></span>
                    <span class="q-sub">+계{{ d.general_group_quota }}</span>
                  </span>
                  <span
                    v-else-if="d.gen > 0"
                    :class="['quota-pill', 'gen', { active: getAppliedMajorType(d.univ, d.major) === '일반' }]"
                    :title="`일반편입 정원: ${d.gen}명`"
                    @click.stop="applyWithSpecificType(d, '일반')"
                  >
                    일반 <strong class="num">{{ d.gen }}</strong>명
                  </span>
                  <span
                    v-else-if="d.is_general_group || (d.general_group_quota > 0)"
                    :class="['quota-pill', 'gen', 'group-pill', { active: getAppliedMajorType(d.univ, d.major) === '일반' }]"
                    :title="`${d.track_group || d.college || '계열'} 일반 통합 ${d.general_group_quota}명`"
                    @click.stop="applyWithSpecificType(d, '일반')"
                  >
                    일반 <strong class="num">{{ d.track_group ? `계${d.general_group_quota}` : '통합' }}</strong>
                  </span>
                  <span v-else class="quota-pill gen zero">
                    일반 <strong class="num">0</strong>명
                  </span>

                  <span
                    v-if="d.bac > 0 && d.track_group && d.bachelor_group_quota > 0"
                    :class="['quota-pill', 'bac', 'has-dual', { active: getAppliedMajorType(d.univ, d.major) === '학사' }]"
                    :title="`개별 학사 ${d.bac}명 + ${d.track_group}(유형2) 통합 ${d.bachelor_group_quota}명`"
                    @click.stop="applyWithSpecificType(d, '학사')"
                  >
                    <span class="q-main">학사 <strong class="num">{{ d.bac }}</strong></span>
                    <span class="q-sub">+계{{ d.bachelor_group_quota }}</span>
                  </span>
                  <span
                    v-else-if="d.bac > 0"
                    :class="['quota-pill', 'bac', { active: getAppliedMajorType(d.univ, d.major) === '학사' }]"
                    :title="`학사편입 정원: ${d.bac}명`"
                    @click.stop="applyWithSpecificType(d, '학사')"
                  >
                    학사 <strong class="num">{{ d.bac }}</strong>명
                  </span>
                  <span
                    v-else-if="!isKyonggiCollegeBacSubMajor(d) && (d.is_bachelor_group || (d.bachelor_group_quota > 0))"
                    :class="['quota-pill', 'bac', 'group-pill', { active: getAppliedMajorType(d.univ, d.major) === '학사' }]"
                    :title="`${d.track_group || d.college || '계열'} 학사 통합 ${d.bachelor_group_quota}명`"
                    @click.stop="applyWithSpecificType(d, '학사')"
                  >
                    학사 <strong class="num">{{ d.track_group ? `계${d.bachelor_group_quota}` : '통합' }}</strong>
                  </span>
                  <span v-else class="quota-pill bac zero">
                    학사 <strong class="num">0</strong>명
                  </span>

                  <span
                    v-if="d.rural > 0"
                    :class="['quota-pill', 'rural', { active: getAppliedMajorType(d.univ, d.major) === '농어촌' }]"
                    :title="`농어촌편입 정원: ${d.rural}명`"
                    @click.stop="applyWithSpecificType(d, '농어촌')"
                  >
                    농어촌 <strong class="num">{{ d.rural }}</strong>명
                  </span>
                  <span
                    v-else-if="d.rural_group_quota > 0"
                    :class="['quota-pill', 'rural', 'group-pill', { active: getAppliedMajorType(d.univ, d.major) === '농어촌' }]"
                    :title="`${d.track_group || '계열'} 농어촌 통합 ${d.rural_group_quota}명`"
                    @click.stop="applyWithSpecificType(d, '농어촌')"
                  >
                    농어촌 <strong class="num">계{{ d.rural_group_quota }}</strong>
                  </span>

                  <span
                    v-if="d.spe > 0"
                    :class="['quota-pill', 'spe', { active: getAppliedMajorType(d.univ, d.major) === '특성화' }]"
                    :title="`특성화고편입 정원: ${d.spe}명`"
                    @click.stop="applyWithSpecificType(d, '특성화')"
                  >
                    특성화 <strong class="num">{{ d.spe }}</strong>명
                  </span>
                  <span
                    v-else-if="d.specialized_group_quota > 0"
                    :class="['quota-pill', 'spe', 'group-pill', { active: getAppliedMajorType(d.univ, d.major) === '특성화' }]"
                    :title="`${d.track_group || '계열'} 특성화 통합 ${d.specialized_group_quota}명`"
                    @click.stop="applyWithSpecificType(d, '특성화')"
                  >
                    특성화 <strong class="num">계{{ d.specialized_group_quota }}</strong>
                  </span>
                </div>

                <span
                  v-if="d.past_count && d.past_count > 0"
                  class="past-mini"
                  :title="`${d.univ} ${d.major} 과거 합격생 ${d.past_count}명`"
                >
                  합격 {{ d.past_count }}
                </span>
                <span
                  v-else
                  class="past-empty-slot"
                  aria-hidden="true"
                ></span>

                <span
                  :class="['pick-status-btn', { active: isMajorApplied(d.univ, d.major) }]"
                  :title="isMajorApplied(d.univ, d.major) ? '담김 (클릭 시 전형 변경 또는 취소)' : '원서 담기'"
                  @click.stop="handleMajorRowClick(d)"
                >
                  {{ isMajorApplied(d.univ, d.major) ? '✓' : '+' }}
                </span>
              </div>
            </div>
          </div>
        </div>
      </div>

      <div class="fast-basket-layout">
        <!-- 좌측 패널: 대학 및 학과 탐색 및 담기 -->
        <div ref="pickerPanelRef" class="panel picker-panel">
          <div class="panel-header">
            <div class="panel-header-left">
              <h3 class="panel-title">지원 대학 · 학과 탐색 및 담기</h3>
              <span class="guide-hint">학과를 클릭하면 즉시 담기/취소됩니다 (지원한 대학 <span class="dot-legend">●</span> 표시)</span>
            </div>
          </div>

          <!-- 3. 대학 선택 UI (깔끔한 드롭다운 및 지원 대학 퀵 뱃지) -->
          <div class="univ-selector-section">
            <div class="univ-selector-row">
              <div class="univ-dropdown-wrap full-width">
                <label class="univ-select-label">탐색 대학 선택</label>
                <select
                  v-model="formUniv"
                  @change="selectFormUniv(formUniv)"
                  class="univ-modern-select"
                >
                  <option v-for="u in sortedUnivList" :key="u" :value="u">
                    {{ isNewQuotaUniv(u) ? '● ' : '○ ' }}{{ u }} {{ appliedUnivSet.has(u) ? '★ (지원 담김)' : '' }}
                  </option>
                </select>
              </div>
            </div>

            <!-- 지원 중인 대학 바로가기 뱃지 (있을 때만 표시) -->
            <div v-if="appliedUnivList.length > 0" class="applied-quick-bar">
              <span class="applied-bar-label">지원 담긴 대학:</span>
              <div class="applied-chips-wrap">
                <button
                  v-for="u in appliedUnivList"
                  :key="u"
                  :class="['applied-quick-chip', { active: formUniv === u, 'is-new-quota': isNewQuotaUniv(u) }]"
                  @click="selectFormUniv(u)"
                  :title="`${u} 바로 이동 ${isNewQuotaUniv(u) ? '(2026 모집요강 등록)' : ''}`"
                >
                  <span class="dot">●</span>
                  {{ u }}
                  <span v-if="isNewQuotaUniv(u)" class="quick-new-dot" title="모집요강 등록 대학">●</span>
                </button>
              </div>
            </div>
          </div>

          <!-- 2 & 4. 선택된 대학의 기출문제 성적 카드 및 18~26년도 직접 입력 / 엑셀 일괄 등록 -->
          <div class="past-exam-box">
            <div class="past-exam-box-header">
              <div class="past-exam-title-group">
                <span class="past-exam-badge">기출 성적</span>
                <strong class="past-exam-univ-name">{{ formUniv }}</strong>
                <span class="past-exam-count" v-if="currentUnivPastExams.length > 0">
                  ({{ currentUnivPastExams.length }}건)
                </span>
                <!-- 한눈에 보는 기출 성적 요약 배지 -->
                <div v-if="currentUnivPastExamStats" class="past-exam-summary-chips">
                  <span class="exam-summary-chip avg" title="기출 내점수 평균">
                    평균 <strong>{{ currentUnivPastExamStats.avgMyScore }}</strong>점
                  </span>
                  <span class="exam-summary-chip latest" title="가장 최근 응시 기출 점수">
                    최근({{ String(currentUnivPastExamStats.latestYear).slice(-2) }}') <strong>{{ currentUnivPastExamStats.latestScore }}</strong>점
                  </span>
                </div>
              </div>
              <div class="past-exam-header-btns">
                <button
                  @click="showPastExamExcelModal = true"
                  class="btn-excel-upload-exam"
                  title="엑셀로 기출 성적 일괄 등록"
                >
                  <Upload :size="13" :stroke-width="2" />
                </button>
                <button
                  @click="showAddPastExamModal = !showAddPastExamModal"
                  class="btn-toggle-add-exam"
                  :title="showAddPastExamModal ? '등록 폼 닫기' : '기출 점수 직접 추가'"
                >
                  {{ showAddPastExamModal ? '입력 닫기 ✕' : '+' }}
                </button>
                <button
                  v-if="currentUnivPastExams.length > 0"
                  @click="isPastExamFolded = !isPastExamFolded"
                  class="btn-fold-exam"
                  :title="isPastExamFolded ? '기출 성적 카드 펼치기' : '기출 성적 카드 접기'"
                >
                  {{ isPastExamFolded ? '펼치기 ▼' : '접기 ▲' }}
                </button>
              </div>
            </div>

            <!-- 18~26년도 점수 직접 입력 폼 (영어 / 수학 / 영+수 구분) -->
            <div v-if="showAddPastExamModal" class="past-exam-form-card">
              <div class="exam-form-header-line">
                <span class="exam-form-title">{{ formUniv }} 기출 점수 등록 (18~26년도)</span>
                <!-- 과목 구분 토글 (영어 / 수학 / 영+수) -->
                <div class="subject-toggle-group">
                  <button
                    type="button"
                    :class="['subject-btn', { active: newPastExam.subject_type === '영어' }]"
                    @click="newPastExam.subject_type = '영어'"
                  >
                    영어만
                  </button>
                  <button
                    type="button"
                    :class="['subject-btn', { active: newPastExam.subject_type === '수학' }]"
                    @click="newPastExam.subject_type = '수학'"
                  >
                    수학만
                  </button>
                  <button
                    type="button"
                    :class="['subject-btn', { active: newPastExam.subject_type === '영+수' }]"
                    @click="newPastExam.subject_type = '영+수'"
                  >
                    영+수 (통합)
                  </button>
                </div>
              </div>

              <div class="exam-form-inputs">
                <!-- 연도 선택 -->
                <div class="exam-input-group year-group">
                  <label>기출 연도</label>
                  <select v-model.number="newPastExam.exam_year" class="exam-form-select">
                    <option v-for="y in [2026, 2025, 2024, 2023, 2022, 2021, 2020, 2019, 2018]" :key="y" :value="y">
                      {{ y }}년도 ({{ String(y).slice(-2) }}')
                    </option>
                  </select>
                </div>

                <!-- 영+수 선택 시: 영어점수, 수학점수, 총점, 평균 -->
                <template v-if="newPastExam.subject_type === '영+수'">
                  <div class="exam-input-group">
                    <label>내 영어 점수 (선택)</label>
                    <input
                      v-model.number="newPastExam.eng_score"
                      @input="onSubScoreChange"
                      type="number"
                      step="0.1"
                      placeholder="예: 70.0"
                      class="exam-form-input"
                    />
                  </div>
                  <div class="exam-input-group">
                    <label>내 수학 점수 (선택)</label>
                    <input
                      v-model.number="newPastExam.math_score"
                      @input="onSubScoreChange"
                      type="number"
                      step="0.1"
                      placeholder="예: 75.0"
                      class="exam-form-input"
                    />
                  </div>
                  <div class="exam-input-group">
                    <label>영+수 총점 (필수)</label>
                    <input
                      v-model.number="newPastExam.my_score"
                      type="number"
                      step="0.1"
                      placeholder="예: 145.0"
                      class="exam-form-input highlight"
                    />
                  </div>
                  <div class="exam-input-group">
                    <label>영+수 총점 평균 (선택)</label>
                    <input
                      v-model.number="newPastExam.avg_score"
                      type="number"
                      step="0.1"
                      placeholder="예: 125.0"
                      class="exam-form-input"
                    />
                  </div>
                </template>

                <!-- 영어만 선택 시 -->
                <template v-else-if="newPastExam.subject_type === '영어'">
                  <div class="exam-input-group">
                    <label>내 영어 총점 (필수)</label>
                    <input
                      v-model.number="newPastExam.my_score"
                      type="number"
                      step="0.1"
                      placeholder="예: 68.5"
                      class="exam-form-input"
                    />
                  </div>
                  <div class="exam-input-group">
                    <label>영어 평균 (선택)</label>
                    <input
                      v-model.number="newPastExam.avg_score"
                      type="number"
                      step="0.1"
                      placeholder="예: 55.0"
                      class="exam-form-input"
                    />
                  </div>
                </template>

                <!-- 수학만 선택 시 -->
                <template v-else-if="newPastExam.subject_type === '수학'">
                  <div class="exam-input-group">
                    <label>내 수학 총점 (필수)</label>
                    <input
                      v-model.number="newPastExam.my_score"
                      type="number"
                      step="0.1"
                      placeholder="예: 72.0"
                      class="exam-form-input"
                    />
                  </div>
                  <div class="exam-input-group">
                    <label>수학 평균 (선택)</label>
                    <input
                      v-model.number="newPastExam.avg_score"
                      type="number"
                      step="0.1"
                      placeholder="예: 60.0"
                      class="exam-form-input"
                    />
                  </div>
                </template>
              </div>

              <div class="exam-form-footer-row">
                <input
                  v-model="newPastExam.memo"
                  type="text"
                  placeholder="메모 (예: 60분 시간 재고 풀이 등 - 선택)"
                  class="exam-form-memo"
                />
                <button
                  @click="savePastExamScore"
                  :disabled="isSavingExam"
                  class="btn-submit-exam"
                >
                  {{ isSavingExam ? '저장 중...' : '기출 점수 저장' }}
                </button>
              </div>
            </div>

            <!-- 등록된 기출 점수 타일 목록 (가로형 컴팩트 카드) -->
            <div v-if="currentUnivPastExams.length > 0 && !isPastExamFolded" class="past-exam-tiles-wrapper">
              <div class="past-exam-tiles" @wheel="handleTilesWheel">
                <div
                  v-for="sc in currentUnivPastExams"
                  :key="sc.id"
                  class="past-exam-tile"
                >
                  <div class="tile-top-row">
                    <span class="exam-year-tag">{{ String(sc.exam_year).slice(-2) }}' 기출</span>
                    <span v-if="sc.univ && sc.univ.includes('(')" class="exam-session-badge">
                      {{ sc.univ.match(/\(([^)]+)\)/)?.[1] }}
                    </span>
                    <span :class="['exam-subj-badge', getSubjClass(sc.subject_type)]">
                      {{ sc.subject_type || '영어' }}
                    </span>
                    <button
                      @click="deletePastExamScore(sc.id)"
                      class="btn-del-exam-score"
                      title="기출 점수 삭제"
                    >
                      ✕
                    </button>
                  </div>

                  <div class="tile-score-row">
                    <div class="exam-score-display">
                      <strong class="val">{{ sc.my_score }}</strong>
                      <span class="unit">점</span>
                    </div>
                    <div
                      v-if="sc.score_gap !== null && sc.score_gap !== undefined"
                      :class="['exam-gap-pill', sc.score_gap >= 0 ? 'plus' : 'minus']"
                      :title="`평균 대비 ${sc.score_gap >= 0 ? '+' : ''}${sc.score_gap}점`"
                    >
                      {{ sc.score_gap >= 0 ? '+' + sc.score_gap : sc.score_gap }}점
                    </div>
                  </div>

                  <!-- 영+수 세부 점수 표시 -->
                  <div v-if="sc.subject_type === '영+수' && (sc.eng_score !== null || sc.math_score !== null)" class="subscore-breakdown">
                    영 {{ sc.eng_score ?? '-' }} · 수 {{ sc.math_score ?? '-' }}
                  </div>

                  <div class="tile-foot-row">
                    <span v-if="sc.avg_score" class="exam-avg-display" :title="`기출 평균 ${sc.avg_score}점`">
                      평균 {{ sc.avg_score }}점
                    </span>
                    <span v-else class="exam-avg-display empty">평균 미등록</span>
                    <span v-if="sc.memo" class="exam-memo-chip" :title="`메모: ${sc.memo}`" style="display: inline-flex; align-items: center; justify-content: center;">
                      <MessageSquare :size="11" :stroke-width="2" />
                    </span>
                  </div>
                </div>
              </div>
            </div>
            <div v-else-if="!isLoadingPastExams && !isPastExamFolded" class="no-past-exam">
              <span v-if="formUniv.includes('단국') && formUniv.includes('천안')">
                단국대학교(천안)은 별도의 기출 시험이 없습니다. (기출 점수는 죽전 캠퍼스에만 해당합니다)
              </span>
              <span v-else>{{ selectedStudent ? `${selectedStudent} 학생의 ${formUniv} 기출 점수 기록이 없습니다.` : '학생을 선택하면 기출 점수가 표시됩니다.' }}</span>
            </div>
          </div>

          <!-- 🔄 학과 변경 진행 중 안내 바 -->
          <div v-if="changingAppTarget" class="change-major-guide-bar">
            <div class="guide-bar-left">
              <span class="guide-badge">🔄 학과 변경 모드</span>
              <span class="guide-text">
                <strong>[{{ changingAppTarget.univ }}]</strong> 기존 <strong>'{{ changingAppTarget.major }}'</strong>을(를) 대체할 학과를 선택하세요.
              </span>
            </div>
            <button @click="cancelChangeMajor" class="btn-cancel-change">변경 취소 ✕</button>
          </div>

          <div :class="['major-filter-row', { 'mobile-majors-collapsed': !isMobileMajorsOpen }]">
            <div class="major-search-wrap">
              <span class="search-input-icon"><Search :size="14" :stroke-width="2" /></span>
              <input
                ref="majorSearchInput"
                v-model="majorKeyword"
                type="text"
                :placeholder="`${formUniv} 학과 검색 (예: 기계, 컴, 경영...)`"
                class="major-search-input with-icon"
              />
              <button v-if="majorKeyword" @click="majorKeyword = ''" class="input-clear-btn">✕</button>
            </div>

            <div class="mini-dept-tabs">
              <button :class="['mini-tab', { active: formDeptFilter === 'ALL' }]" @click="formDeptFilter = 'ALL'">전체</button>
              <button :class="['mini-tab', { active: formDeptFilter === '자연' }]" @click="formDeptFilter = '자연'">자연</button>
              <button :class="['mini-tab', { active: formDeptFilter === '인문' }]" @click="formDeptFilter = '인문'">인문</button>
            </div>
          </div>

          <div
            :class="['form-major-section-label', { 'is-mobile-open': isMobileMajorsOpen }]"
            @click="toggleMobileMajors"
          >
            <div class="label-left">
              <span class="label-icon"><ClipboardList :size="14" :stroke-width="2.2" /></span>
              <span class="label-text">2026 선발 학과 (클릭 시 원서 담기)</span>
              <span class="label-badge">{{ filteredFormMajors.length }}개</span>
            </div>
            <div class="mobile-majors-toggle-hint" aria-hidden="true">
              <span>{{ isMobileMajorsOpen ? '접기' : '펼치기' }}</span>
              <span class="arrow">{{ isMobileMajorsOpen ? '▲' : '▼' }}</span>
            </div>
            <div v-if="currentUnivHasExtraQuotas" class="label-right-cols extra-cols">
              <span
                class="col-head gen"
                @click="stealthPlacementMode > 0 && setPlacementApplyType('일반')"
              >일반</span>
              <span
                class="col-head bac"
                @click="stealthPlacementMode > 0 && setPlacementApplyType('학사')"
              >학사</span>
              <span class="col-head rural">농어촌</span>
              <span class="col-head spe">특성화</span>
              <span class="col-head past">과거합격</span>
              <span class="col-head btn">담기</span>
            </div>
            <div v-else class="label-right-cols">
              <span
                class="col-head gen"
                @click="stealthPlacementMode > 0 && setPlacementApplyType('일반')"
              >일반정원</span>
              <span
                class="col-head bac"
                @click="stealthPlacementMode > 0 && setPlacementApplyType('학사')"
              >학사정원</span>
              <span class="col-head past">과거합격</span>
              <span class="col-head btn">담기</span>
            </div>
          </div>

          <!-- 🔐 2단계(선생님 혼자 보기) 전용 배치참고표 요약 및 정렬 바 (0/1단계에선 DOM에 아예 존재하지 않음) -->
          <div v-if="stealthPlacementMode === 2" :class="['stealth-placement-panel', { 'mobile-majors-collapsed': !isMobileMajorsOpen }]">
            <div class="sp-panel-head">
              <div class="sp-title-wrap">
                <strong class="sp-title">{{ formUniv }} 배치참고표 ({{ placementApplyType }})</strong>
                <span class="sp-sub">Esc 누르면 즉시 숨김</span>
              </div>
              <div class="sp-actions">
                <div class="sp-track-group">
                  <button
                    type="button"
                    :class="['sp-track-btn', { active: placementApplyType === '학사' }]"
                    @click="setPlacementApplyType('학사')"
                  >학사 기준</button>
                  <button
                    type="button"
                    :class="['sp-track-btn', { active: placementApplyType === '일반' }]"
                    @click="setPlacementApplyType('일반')"
                  >일반 기준</button>
                </div>
                <div class="sp-sort-group">
                  <button
                    type="button"
                    :class="['sp-sort-btn', { active: placementSortMode === 'default' }]"
                    @click="placementSortMode = 'default'"
                  >기본순</button>
                  <button
                    type="button"
                    :class="['sp-sort-btn', { active: placementSortMode === 'asc' }]"
                    @click="placementSortMode = 'asc'"
                  >상위순위순↑</button>
                  <button
                    type="button"
                    :class="['sp-sort-btn', { active: placementSortMode === 'desc' }]"
                    @click="placementSortMode = 'desc'"
                  >하위순위순↓</button>
                </div>
                <button type="button" class="sp-manage-btn" @click="openPlacementManageModal">배치표 관리</button>
                <button type="button" class="sp-hide-btn" @click="hideStealthMode">숨기기</button>
              </div>
            </div>

            <div v-if="currentUnivPlacementGroups.hum.length > 0 || currentUnivPlacementGroups.nat.length > 0" class="sp-ranks-body">
              <div v-if="currentUnivPlacementGroups.hum.length > 0" class="sp-dept-line">
                <span class="sp-dept-badge hum">인문</span>
                <div class="sp-chips">
                  <span
                    v-for="r in currentUnivPlacementGroups.hum"
                    :key="r.id || `${r.apply_type}-${r.major}`"
                    class="sp-rank-chip"
                    :title="getPlacementTooltip(r)"
                  >
                    <strong class="sp-num">{{ r.rank_order }}</strong>{{ r.major }}
                    <span v-if="r.score_band || r.note" class="sp-band">{{ r.score_band || r.note }}</span>
                  </span>
                </div>
              </div>
              <div v-if="currentUnivPlacementGroups.nat.length > 0" class="sp-dept-line">
                <span class="sp-dept-badge nat">자연</span>
                <div class="sp-chips">
                  <span
                    v-for="r in currentUnivPlacementGroups.nat"
                    :key="r.id || `${r.apply_type}-${r.major}`"
                    class="sp-rank-chip"
                    :title="getPlacementTooltip(r)"
                  >
                    <strong class="sp-num">{{ r.rank_order }}</strong>{{ r.major }}
                    <span v-if="r.score_band || r.note" class="sp-band">{{ r.score_band || r.note }}</span>
                  </span>
                </div>
              </div>
            </div>
            <div v-else class="sp-empty-hint">
              {{ formUniv }} ({{ placementApplyType }}) 배치참고표 데이터가 아직 없습니다. [배치표 관리]에서 엑셀을 등록하거나 채팅창에 엑셀 파일을 올려주세요.
            </div>
          </div>

          <div :class="['quick-major-list', { 'mobile-majors-collapsed': !isMobileMajorsOpen }]">
            <div
              v-for="section in groupedFormSections"
              :key="section.key"
              :class="['track-group-section', section.tgToneClass, { 'has-tg-rail': !!section.trackGroupName }]"
            >
              <!-- 🏛️ 계열(유형2) 통합선발 인라인 행 (해당 계열 소속 단과대/학과 바로 위 배치) -->
              <div
                v-if="section.trackGroupRow"
                :class="['major-pick-row', 'track-group-inline-row', { selected: isMajorApplied(section.trackGroupRow.univ, section.trackGroupRow.major) }]"
                @click="handleMajorRowClick(section.trackGroupRow)"
              >
                <div class="major-left">
                  <span :class="['dept-pill', getDeptPillClass(section.trackGroupRow.dept)]">{{ section.trackGroupRow.dept }}</span>
                  <span class="track-group-inline-badge">계열(유형2)</span>
                  <span class="major-title track-group-inline-title" :title="section.trackGroupRow.major">{{ section.trackGroupName }}*</span>
                  <span
                    v-if="getCombinedApplicants(section.trackGroupRow).length > 0"
                    class="major-applicant-pill"
                    :title="getMajorApplicantTooltip(section.trackGroupRow)"
                  >{{ getCombinedApplicants(section.trackGroupRow).length }}명</span>
                </div>

                <div :class="['major-right', { 'extra-cols': currentUnivHasExtraQuotas }]">
                  <template v-if="currentUnivHasExtraQuotas">
                    <div class="quota-tag-group extra-cols">
                      <span
                        v-if="section.trackGroupRow.gen > 0"
                        :class="['quota-pill', 'gen', { active: getAppliedMajorType(section.trackGroupRow.univ, section.trackGroupRow.major) === '일반' }]"
                        :title="`${section.trackGroupRow.major} 일반 ${section.trackGroupRow.gen}명 담기`"
                        @click.stop="applyWithSpecificType(section.trackGroupRow, '일반')"
                      >일반 <strong class="num">{{ section.trackGroupRow.gen }}</strong></span>
                      <span v-else class="quota-slot-blank gen" aria-hidden="true"></span>

                      <span
                        v-if="section.trackGroupRow.bac > 0"
                        :class="['quota-pill', 'bac', { active: getAppliedMajorType(section.trackGroupRow.univ, section.trackGroupRow.major) === '학사' }]"
                        :title="`${section.trackGroupRow.major} 학사 ${section.trackGroupRow.bac}명 담기`"
                        @click.stop="applyWithSpecificType(section.trackGroupRow, '학사')"
                      >학사 <strong class="num">{{ section.trackGroupRow.bac }}</strong></span>
                      <span v-else class="quota-slot-blank bac" aria-hidden="true"></span>

                      <span
                        v-if="section.trackGroupRow.rural > 0"
                        :class="['quota-pill', 'rural', { active: getAppliedMajorType(section.trackGroupRow.univ, section.trackGroupRow.major) === '농어촌' }]"
                        :title="`${section.trackGroupRow.major} 농어촌 ${section.trackGroupRow.rural}명 담기`"
                        @click.stop="applyWithSpecificType(section.trackGroupRow, '농어촌')"
                      >농어촌 <strong class="num">{{ section.trackGroupRow.rural }}</strong></span>
                      <span v-else class="quota-slot-blank rural" aria-hidden="true"></span>

                      <span
                        v-if="section.trackGroupRow.spe > 0"
                        :class="['quota-pill', 'spe', { active: getAppliedMajorType(section.trackGroupRow.univ, section.trackGroupRow.major) === '특성화' }]"
                        :title="`${section.trackGroupRow.major} 특성화 ${section.trackGroupRow.spe}명 담기`"
                        @click.stop="applyWithSpecificType(section.trackGroupRow, '특성화')"
                      >특성화 <strong class="num">{{ section.trackGroupRow.spe }}</strong></span>
                      <span v-else class="quota-slot-blank spe" aria-hidden="true"></span>
                    </div>
                  </template>
                  <template v-else>
                    <div class="quota-tag-group">
                      <span
                        v-if="section.trackGroupRow.gen > 0"
                        :class="['quota-pill', 'gen', { active: getAppliedMajorType(section.trackGroupRow.univ, section.trackGroupRow.major) === '일반' }]"
                        :title="`${section.trackGroupRow.major} 일반 ${section.trackGroupRow.gen}명 담기`"
                        @click.stop="applyWithSpecificType(section.trackGroupRow, '일반')"
                      >일반 <strong class="num">{{ section.trackGroupRow.gen }}</strong>명</span>
                      <span v-else class="quota-slot-blank gen std" aria-hidden="true"></span>

                      <span
                        v-if="section.trackGroupRow.bac > 0"
                        :class="['quota-pill', 'bac', { active: getAppliedMajorType(section.trackGroupRow.univ, section.trackGroupRow.major) === '학사' }]"
                        :title="`${section.trackGroupRow.major} 학사 ${section.trackGroupRow.bac}명 담기`"
                        @click.stop="applyWithSpecificType(section.trackGroupRow, '학사')"
                      >학사 <strong class="num">{{ section.trackGroupRow.bac }}</strong>명</span>
                      <span v-else class="quota-slot-blank bac std" aria-hidden="true"></span>
                    </div>
                  </template>

                  <span
                    v-if="section.trackGroupRow.past_admissions && section.trackGroupRow.past_admissions.length > 0"
                    class="past-mini"
                    :title="getPastTooltip(section.trackGroupRow.past_admissions)"
                  >합격 {{ section.trackGroupRow.past_admissions.length }}</span>
                  <span v-else class="past-empty-slot" aria-hidden="true"></span>

                  <div
                    class="pick-action-container"
                    @mouseenter="onHoverPickBtn(section.trackGroupRow)"
                    @mouseleave="onLeavePickBtn(section.trackGroupRow)"
                  >
                    <transition name="popover-fade">
                      <div
                        v-if="hoveredMajorId === section.trackGroupRow.id && getAvailableTracks(section.trackGroupRow).length > 0"
                        class="quick-track-popover"
                        @click.stop
                      >
                        <div class="popover-track-list">
                          <span class="popover-title">전형:</span>
                          <button
                            v-for="opt in getAvailableTracks(section.trackGroupRow)"
                            :key="opt.type"
                            type="button"
                            :class="['popover-track-btn', opt.badgeClass, { current: getAppliedMajorType(section.trackGroupRow.univ, section.trackGroupRow.major) === opt.type }]"
                            @click.stop="applyWithSpecificType(section.trackGroupRow, opt.type)"
                            :title="`${opt.label} (${opt.quotaText}) 담기`"
                          >
                            <span class="track-name">{{ opt.type }}</span>
                            <span class="track-q">{{ opt.quotaText }}</span>
                            <span v-if="getAppliedMajorType(section.trackGroupRow.univ, section.trackGroupRow.major) === opt.type" class="applied-check">✓</span>
                          </button>
                          <button
                            v-if="isMajorApplied(section.trackGroupRow.univ, section.trackGroupRow.major)"
                            type="button"
                            class="popover-remove-btn"
                            @click.stop="handleRemoveApplicationByDept(section.trackGroupRow)"
                          >취소</button>
                        </div>
                        <div class="popover-arrow"></div>
                      </div>
                    </transition>

                    <span
                      :class="['pick-status-btn', { active: isMajorApplied(section.trackGroupRow.univ, section.trackGroupRow.major) }]"
                      :title="isMajorApplied(section.trackGroupRow.univ, section.trackGroupRow.major) ? '담김 (마우스 오버로 전형 변경/취소)' : '원서 담기 (마우스 오버로 전형 선택)'"
                      @click.stop="handlePickBtnClick(section.trackGroupRow)"
                    >
                      {{ isMajorApplied(section.trackGroupRow.univ, section.trackGroupRow.major) ? '✓' : '+' }}
                    </span>
                  </div>
                </div>
              </div>

              <div
                v-for="group in section.colleges"
                :key="group.college || 'all'"
                :class="['college-group-section', { 'nested-in-track': !!section.trackGroupRow }]"
              >
                <!-- 🏛️ 단과대학(계열) 그룹 헤더 (단과대 구분이 있는 대학) -->
                <div
                  v-if="group.college"
                  :class="[
                    'college-group-header',
                    {
                      'is-clickable-bac': isKyonggiColGroup(formUniv, group.college, group),
                      selected: isKyonggiColGroup(formUniv, group.college, group) && isMajorApplied(formUniv, group.college)
                    }
                  ]"
                  @click="isKyonggiColGroup(formUniv, group.college, group) && handleCollegeBacClick(group)"
                >
                  <div class="college-header-left">
                    <span class="college-icon"><Building2 :size="13" :stroke-width="2.2" /></span>
                    <strong class="college-name">{{ group.college }}</strong>
                    <span class="college-badge">{{ group.majors.length }}개 학과</span>
                    <template v-if="isKyonggiColGroup(formUniv, group.college, group)">
                      <span
                        :class="['quota-pill', 'bac', 'college-bac-pill', { active: getAppliedMajorType(formUniv, group.college) === '학사' }]"
                        :title="`${group.college} 학사 ${group.bachelor_group_quota}명 (클릭 시 학사 전형으로 학부 담기)`"
                        @click.stop="handleCollegeBacClick(group)"
                      >
                        학사 <strong class="num">{{ group.bachelor_group_quota }}</strong>명
                      </span>
                      <span
                        v-if="group.college_applicants && group.college_applicants.length > 0"
                        class="college-bac-apps-chip"
                        :title="getCollegeApplicantTooltip(group)"
                      >
                        지원 {{ group.college_applicants.length }}명 ({{ group.college_applicants.map(a => a.student_name).join(', ') }})
                      </span>
                    </template>
                  </div>
                  <div
                    v-if="isKyonggiColGroup(formUniv, group.college, group) || group.general_group_quota > 0 || group.bachelor_group_quota > 0 || (group.trackGroupNotes && group.trackGroupNotes.length > 0)"
                    class="college-header-right"
                  >
                    <template v-if="isKyonggiColGroup(formUniv, group.college, group)">
                      <span
                        :class="['pick-status-btn', { active: isMajorApplied(formUniv, group.college) }]"
                        :title="isMajorApplied(formUniv, group.college) ? '학부 학사 원서 담김 (클릭 시 취소)' : `${group.college} 학사 ${group.bachelor_group_quota}명 담기`"
                        @click.stop="handleCollegeBacClick(group)"
                      >
                        {{ isMajorApplied(formUniv, group.college) ? '✓' : '+' }}
                      </span>
                    </template>
                    <template v-else>
                      <span v-if="group.general_group_quota > 0" class="group-quota-badge gen-group" :title="`${group.college} 일반 광역/통합 ${group.general_group_quota}명 선발`">
                        일반 통합 <strong class="group-quota-num">{{ group.general_group_quota }}명</strong>
                      </span>
                      <span v-if="group.bachelor_group_quota > 0" class="group-quota-badge" :title="`${group.college} 학사 통합 ${group.bachelor_group_quota}명 선발`">
                        <GraduationCap :size="12" />
                        학사 통합 <strong class="group-quota-num">{{ group.bachelor_group_quota }}명</strong>
                      </span>
                      <span
                        v-for="tgNote in (group.trackGroupNotes || [])"
                        :key="tgNote"
                        class="college-tg-note-badge"
                      >
                        {{ tgNote }}
                      </span>
                    </template>
                  </div>
                </div>

                <!-- 소속 학과 리스트 -->
                <div class="college-major-list">
                  <div
                    v-for="d in group.majors"
                    :key="d.id"
                    :class="[
                      'major-pick-row',
                      {
                        selected: isMajorApplied(d.univ, d.major),
                        'is-tg-excluded': section.trackGroupName && !d.track_group
                      }
                    ]"
                    @click="handleMajorRowClick(d)"
                  >
                    <div class="major-left">
                      <span :class="['dept-pill', getDeptPillClass(d.dept)]">{{ d.dept }}</span>
                      <div class="major-title-stack">
                        <div class="major-title-row">
                          <span class="major-title" :title="d.major">{{ d.major }}</span>
                          <span
                            v-if="getKauIntegratedSubMajors(d.univ, d.major)"
                            class="sub-group-chip"
                            :title="`${d.major} 통합 모집: ${getKauIntegratedSubMajors(d.univ, d.major)}`"
                          >단과대 통합</span>
                          <span
                            v-if="d.sub_group"
                            class="sub-group-chip"
                            :title="`${d.sub_group} 내 통합 모집 (정원 합산 1회)`"
                          >학부통합</span>
                          <span
                            v-if="d.track_group && !d.gen && !d.bac && !d.rural && !d.spe"
                            class="track-only-chip"
                            :title="`${d.track_group}(유형2) 통합선발 전용 학과`"
                          >계열전용</span>
                          <span
                            v-if="section.trackGroupName && !d.track_group"
                            class="tg-excluded-chip"
                            :title="`${section.trackGroupName}(유형2) 통합선발 미포함 (개별전형만 선발)`"
                          >계열제외</span>
                          <span
                            v-if="getCombinedApplicants(d).length > 0"
                            class="major-applicant-pill"
                            :title="getMajorApplicantTooltip(d)"
                          >{{ getCombinedApplicants(d).length }}명</span>
                          <span
                            v-if="stealthPlacementMode === 2 && getPlacementRank(d.univ, d.major, d.dept, placementApplyType)"
                            class="placement-rank-pill"
                            :title="getPlacementTooltip(getPlacementRank(d.univ, d.major, d.dept, placementApplyType))"
                          >
                            {{ getPlacementRank(d.univ, d.major, d.dept, placementApplyType).rank_order }}위
                          </span>
                        </div>
                        <div
                          v-if="getKauIntegratedSubMajors(d.univ, d.major)"
                          class="kau-submajors-subline"
                          :title="getKauIntegratedSubMajors(d.univ, d.major)"
                        >
                          {{ getKauIntegratedSubMajors(d.univ, d.major) }}
                        </div>
                      </div>
                    </div>

                    <div :class="['major-right', { 'extra-cols': currentUnivHasExtraQuotas }]">
                      <template v-if="currentUnivHasExtraQuotas">
                        <div class="quota-tag-group extra-cols">
                          <!-- 일반 -->
                          <span
                            v-if="d.gen > 0 && d.track_group && d.general_group_quota > 0"
                            :class="['quota-pill', 'gen', 'has-dual', { active: getAppliedMajorType(d.univ, d.major) === '일반' }]"
                            :title="`개별 일반 ${d.gen}명 + ${d.track_group}(유형2) 통합 ${d.general_group_quota}명 (클릭 시 일반 전형 선택)`"
                            @click.stop="applyWithSpecificType(d, '일반')"
                          >
                            <span class="q-main">일반 <strong class="num">{{ d.gen }}</strong></span>
                            <span class="q-sub">+계{{ d.general_group_quota }}</span>
                          </span>
                          <span
                            v-else-if="d.gen > 0"
                            :class="['quota-pill', 'gen', { active: getAppliedMajorType(d.univ, d.major) === '일반' }]"
                            :title="`일반편입 정원: ${d.gen}명 (클릭 시 일반 전형으로 선택)`"
                            @click.stop="applyWithSpecificType(d, '일반')"
                          >
                            일반 <strong class="num">{{ d.gen }}</strong>
                          </span>
                          <span
                            v-else-if="d.is_general_group || (d.general_group_quota > 0)"
                            :class="['quota-pill', 'gen', 'group-pill', { active: getAppliedMajorType(d.univ, d.major) === '일반' }]"
                            :title="`${d.track_group || d.college || '계열'} 일반편입 통합 ${d.general_group_quota}명 선발 (클릭 시 일반 전형으로 선택)`"
                            @click.stop="applyWithSpecificType(d, '일반')"
                          >
                            일반 <strong class="num">{{ d.track_group ? `계${d.general_group_quota}` : '통합' }}</strong>
                          </span>
                          <span v-else class="quota-slot-blank gen" aria-hidden="true"></span>

                          <!-- 학사 -->
                          <span
                            v-if="d.bac > 0 && d.track_group && d.bachelor_group_quota > 0"
                            :class="['quota-pill', 'bac', 'has-dual', { active: getAppliedMajorType(d.univ, d.major) === '학사' }]"
                            :title="`개별 학사 ${d.bac}명 + ${d.track_group}(유형2) 통합 ${d.bachelor_group_quota}명 (클릭 시 학사 전형 선택)`"
                            @click.stop="applyWithSpecificType(d, '학사')"
                          >
                            <span class="q-main">학사 <strong class="num">{{ d.bac }}</strong></span>
                            <span class="q-sub">+계{{ d.bachelor_group_quota }}</span>
                          </span>
                          <span
                            v-else-if="d.bac > 0"
                            :class="['quota-pill', 'bac', { active: getAppliedMajorType(d.univ, d.major) === '학사' }]"
                            :title="`학사편입 정원: ${d.bac}명 (클릭 시 학사 전형으로 선택)`"
                            @click.stop="applyWithSpecificType(d, '학사')"
                          >
                            학사 <strong class="num">{{ d.bac }}</strong>
                          </span>
                          <span
                            v-else-if="!isKyonggiCollegeBacSubMajor(d) && (d.is_bachelor_group || (d.bachelor_group_quota > 0))"
                            :class="['quota-pill', 'bac', 'group-pill', { active: getAppliedMajorType(d.univ, d.major) === '학사' }]"
                            :title="`${d.track_group || d.college || '단과대'} 학사편입 통합 ${d.bachelor_group_quota}명 선발 (클릭 시 학사 전형으로 선택)`"
                            @click.stop="applyWithSpecificType(d, '학사')"
                          >
                            학사 <strong class="num">{{ d.track_group ? `계${d.bachelor_group_quota}` : '통합' }}</strong>
                          </span>
                          <span v-else class="quota-slot-blank bac" aria-hidden="true"></span>

                          <!-- 농어촌 -->
                          <span
                            v-if="d.rural > 0 && d.track_group && d.rural_group_quota > 0"
                            :class="['quota-pill', 'rural', 'has-dual', { active: getAppliedMajorType(d.univ, d.major) === '농어촌' }]"
                            :title="`개별 농어촌 ${d.rural}명 + ${d.track_group}(유형2) 통합 ${d.rural_group_quota}명`"
                            @click.stop="applyWithSpecificType(d, '농어촌')"
                          >
                            <span class="q-main">농어촌 <strong class="num">{{ d.rural }}</strong></span>
                            <span class="q-sub">+계{{ d.rural_group_quota }}</span>
                          </span>
                          <span
                            v-else-if="d.rural > 0"
                            :class="['quota-pill', 'rural', { active: getAppliedMajorType(d.univ, d.major) === '농어촌' }]"
                            :title="`농어촌편입 정원: ${d.rural}명 (클릭 시 농어촌 전형으로 선택)`"
                            @click.stop="applyWithSpecificType(d, '농어촌')"
                          >
                            농어촌 <strong class="num">{{ d.rural }}</strong>
                          </span>
                          <span
                            v-else-if="d.rural_group_quota > 0"
                            :class="['quota-pill', 'rural', 'group-pill', { active: getAppliedMajorType(d.univ, d.major) === '농어촌' }]"
                            :title="`${d.track_group || '계열'} 농어촌 통합 ${d.rural_group_quota}명 (클릭 시 농어촌 전형으로 선택)`"
                            @click.stop="applyWithSpecificType(d, '농어촌')"
                          >
                            농어촌 <strong class="num">계{{ d.rural_group_quota }}</strong>
                          </span>
                          <span v-else class="quota-slot-blank rural" aria-hidden="true"></span>

                          <!-- 특성화 / 재직자 -->
                          <span
                            v-if="d.spe > 0 && d.track_group && d.specialized_group_quota > 0"
                            :class="['quota-pill', 'spe', 'has-dual', { active: getAppliedMajorType(d.univ, d.major) === '특성화' }]"
                            :title="`개별 특성화 ${d.spe}명 + ${d.track_group}(유형2) 통합 ${d.specialized_group_quota}명`"
                            @click.stop="applyWithSpecificType(d, '특성화')"
                          >
                            <span class="q-main">특성화 <strong class="num">{{ d.spe }}</strong></span>
                            <span class="q-sub">+계{{ d.specialized_group_quota }}</span>
                          </span>
                          <span
                            v-else-if="d.spe > 0"
                            :class="['quota-pill', 'spe', { active: getAppliedMajorType(d.univ, d.major) === '특성화' }]"
                            :title="`특성화고편입 정원: ${d.spe}명 (클릭 시 특성화 전형으로 선택)`"
                            @click.stop="applyWithSpecificType(d, '특성화')"
                          >
                            특성화 <strong class="num">{{ d.spe }}</strong>
                          </span>
                          <span
                            v-else-if="d.specialized_group_quota > 0"
                            :class="['quota-pill', 'spe', 'group-pill', { active: getAppliedMajorType(d.univ, d.major) === '특성화' }]"
                            :title="`${d.track_group || '계열'} 특성화 통합 ${d.specialized_group_quota}명 (클릭 시 특성화 전형으로 선택)`"
                            @click.stop="applyWithSpecificType(d, '특성화')"
                          >
                            특성화 <strong class="num">계{{ d.specialized_group_quota }}</strong>
                          </span>
                          <span v-else class="quota-slot-blank spe" aria-hidden="true"></span>
                        </div>
                      </template>
                      <template v-else>
                        <div class="quota-tag-group">
                          <span
                            v-if="d.gen > 0"
                            :class="['quota-pill', 'gen', { active: getAppliedMajorType(d.univ, d.major) === '일반' }]"
                            :title="`일반편입 정원: ${d.gen || 0}명`"
                            @click.stop="applyWithSpecificType(d, '일반')"
                          >
                            일반 <strong class="num">{{ d.gen || 0 }}</strong>명
                          </span>
                          <span
                            v-else-if="d.is_general_group || (d.general_group_quota > 0)"
                            :class="['quota-pill', 'gen', 'group-pill', { active: getAppliedMajorType(d.univ, d.major) === '일반' }]"
                            :title="`${d.college || '계열'} 일반편입 통합 ${d.general_group_quota}명 선발`"
                            @click.stop="applyWithSpecificType(d, '일반')"
                          >
                            일반 <strong class="num">통합</strong>
                          </span>
                          <span v-else class="quota-slot-blank gen std" aria-hidden="true"></span>

                          <span
                            v-if="d.bac > 0"
                            :class="['quota-pill', 'bac', { active: getAppliedMajorType(d.univ, d.major) === '학사' }]"
                            :title="`학사편입 정원: ${d.bac || 0}명`"
                            @click.stop="applyWithSpecificType(d, '학사')"
                          >
                            학사 <strong class="num">{{ d.bac || 0 }}</strong>명
                          </span>
                          <span
                            v-else-if="!isKyonggiCollegeBacSubMajor(d) && (d.is_bachelor_group || (d.bachelor_group_quota > 0))"
                            :class="['quota-pill', 'bac', 'group-pill', { active: getAppliedMajorType(d.univ, d.major) === '학사' }]"
                            :title="`${d.college || '단과대'} 학사편입 통합 ${d.bachelor_group_quota}명 선발`"
                            @click.stop="applyWithSpecificType(d, '학사')"
                          >
                            학사 <strong class="num">통합</strong>
                          </span>
                          <span v-else class="quota-slot-blank bac std" aria-hidden="true"></span>
                        </div>
                      </template>

                      <span
                        v-if="d.past_admissions && d.past_admissions.length > 0"
                        class="past-mini"
                        :title="getPastTooltip(d.past_admissions)"
                      >
                        합격 {{ d.past_admissions.length }}
                      </span>
                      <span
                        v-else
                        class="past-empty-slot"
                        aria-hidden="true"
                      ></span>
                      <div
                        class="pick-action-container"
                        @mouseenter="onHoverPickBtn(d)"
                        @mouseleave="onLeavePickBtn(d)"
                      >
                        <!-- 마우스 오버 시 옆에 뜨는 간편 전형 선택 팝오버 -->
                        <transition name="popover-fade">
                          <div
                            v-if="hoveredMajorId === d.id && getAvailableTracks(d).length > 0"
                            class="quick-track-popover"
                            @click.stop
                          >
                            <div class="popover-track-list">
                              <span class="popover-title">전형:</span>
                              <button
                                v-for="opt in getAvailableTracks(d)"
                                :key="opt.type"
                                type="button"
                                :class="['popover-track-btn', opt.badgeClass, { current: getAppliedMajorType(d.univ, d.major) === opt.type }]"
                                @click.stop="applyWithSpecificType(d, opt.type)"
                                :title="`${opt.label} (${opt.quotaText}) 담기`"
                              >
                                <span class="track-name">{{ opt.type }}</span>
                                <span class="track-q">{{ opt.quotaText }}</span>
                                <span v-if="getAppliedMajorType(d.univ, d.major) === opt.type" class="applied-check">✓</span>
                              </button>

                              <button
                                v-if="isMajorApplied(d.univ, d.major)"
                                type="button"
                                class="popover-remove-btn"
                                title="원서 접수 취소"
                                @click.stop="handleRemoveApplicationByDept(d)"
                              >
                                취소
                              </button>
                            </div>
                            <div class="popover-arrow"></div>
                          </div>
                        </transition>

                        <span
                          :class="['pick-status-btn', { active: isMajorApplied(d.univ, d.major) }]"
                          :title="isMajorApplied(d.univ, d.major) ? '담김 (마우스 오버로 전형 변경/취소)' : '원서 담기 (마우스 오버로 전형 선택)'"
                          @click.stop="handlePickBtnClick(d)"
                        >
                          {{ isMajorApplied(d.univ, d.major) ? '✓' : '+' }}
                        </span>
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            </div>

            <div v-if="groupedFormSections.length === 0" class="empty-list-box">
              조건에 맞는 학과가 없습니다.
            </div>
          </div>

          <!-- 🏛️ [신규] 현행 미선발 / 개편 과거 학과 (과거 합격생 조회용 접이식 영역) -->
          <div v-if="closedFormMajors.length > 0" class="closed-form-accordion">
            <button
              type="button"
              class="closed-form-toggle-btn"
              @click="isClosedTab2Open = !isClosedTab2Open"
            >
              <div class="btn-left">
                <span class="icon"><Archive :size="16" :stroke-width="2" /></span>
                <span class="title">현행 미선발 / 개편 학과 (과거 합격생 조회)</span>
                <span class="closed-count-badge">{{ closedFormMajors.length }}개</span>
              </div>
              <div class="btn-right">
                <span class="hint">{{ isClosedTab2Open ? '접기' : '펼치기' }}</span>
                <span class="arrow">{{ isClosedTab2Open ? '▲' : '▼' }}</span>
              </div>
            </button>

            <div v-if="isClosedTab2Open" class="closed-form-content">
              <div class="closed-form-notice">
                <span style="display: inline-flex; align-items: center; gap: 6px;">
                  <Info :size="14" :stroke-width="2" />
                  <span>현행 모집요강 미선발 학과 (원서 담기 불가 · 과거 합격생 성적 참고용)</span>
                </span>
              </div>

              <!-- 컬럼 정렬 헤더 바 -->
              <div class="closed-list-header">
                <span class="col-head major">모집단위 (과거 개설 학과)</span>
                <span class="col-head past">과거 합격생 성적 이력</span>
                <span class="col-head btn">원서 담기</span>
              </div>

              <div class="closed-form-list">
                <div
                  v-for="d in closedFormMajors"
                  :key="d.id"
                  class="closed-major-item"
                >
                  <div class="closed-item-main">
                    <div class="major-left">
                      <span :class="['dept-pill', getDeptPillClass(d.dept)]">{{ d.dept }}</span>
                      <strong class="major-title" :title="d.major">{{ d.major }}</strong>
                      <span class="closed-tag">미모집</span>
                    </div>

                    <!-- 🌟 과거 합격자 접고 펼 필요 없이 바로 옆에 표시 -->
                    <div class="major-mid-past">
                      <div v-if="d.past_admissions && d.past_admissions.length > 0" class="past-tag-list inline-past">
                        <div
                          v-for="(past, pIdx) in d.past_admissions"
                          :key="pIdx"
                          class="past-student-tag mini"
                        >
                          <span class="tag-year">{{ String(past.year).slice(-2) }}'</span>
                          <span :class="['tag-type', getTagTypeClass(past.type)]">
                            {{ past.type }}
                          </span>
                          <span class="tag-name">{{ past.student_name }}</span>
                          <span class="tag-score">
                            <template v-if="past.eng && past.eng !== '-'">영{{ past.eng }}</template>
                            <template v-if="past.eng && past.eng !== '-' && past.math && past.math !== '-' && Number(past.math) > 0"> / </template>
                            <template v-if="past.math && past.math !== '-' && Number(past.math) > 0">수{{ past.math }}</template>
                            <template v-if="(!past.eng || past.eng === '-') && (!past.math || past.math === '-' || Number(past.math) <= 0)">-</template>
                          </span>
                        </div>
                      </div>
                      <span v-else class="empty-past-hint">과거 합격 이력 없음</span>
                    </div>

                    <div class="major-right">
                      <span
                        class="pick-status-btn disabled"
                        title="현행 미선발 학과이므로 원서에 담을 수 없습니다"
                        @click.stop="alertClosedDepartment"
                      >
                        담기 불가
                      </span>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- 우측 패널: 학생 지원 현황 & 특이사항 비고 & 성적 유사 선배 합격 진학 대학 -->
        <div class="panel list-panel">
          <div class="panel-header">
            <div class="panel-header-left">
              <h3 class="panel-title" style="display: flex; align-items: center; gap: 6px;">
                <ClipboardList :size="16" :stroke-width="2" />
                <span>{{ selectedStudent }} 학생 지원 정보</span>
              </h3>
              <span class="count-tag">총 {{ studentApplications.length }}개교</span>
            </div>
            <button
              @click="openPrintModal"
              :disabled="!selectedStudent || studentApplications.length === 0"
              class="btn-open-print-modal"
              title="지원 대학:학과 리스트를 PNG 이미지로 저장하거나 인쇄합니다"
            >
              <Printer :size="13" :stroke-width="2" />
              <span>지원표 출력 / PNG</span>
            </button>
          </div>

          <!-- 🎯 [요청 2] 가고싶은 학과 1/2순위, 기피 학과, 토익 점수, 학점(4.5) 입력 카드 -->
          <div class="student-pref-card">
            <div class="pref-card-body">
              <div class="pref-grid-row">
                <div class="pref-field-group">
                  <div class="pref-label-row">
                    <label class="pref-label">
                      <span class="rank-badge r1">1순위 학과</span>
                    </label>
                  </div>
                  <input
                    v-model="studentProfile.pref_major_1"
                    @blur="autoSaveStudentProfile"
                    placeholder=""
                    class="pref-input"
                  />
                </div>
                <div class="pref-field-group">
                  <div class="pref-label-row with-action">
                    <label class="pref-label">
                      <span class="rank-badge r2">2순위 학과</span>
                    </label>
                    <div class="pref-actions">
                      <span v-if="profileSaveMsg" class="pref-save-status">{{ profileSaveMsg }}</span>
                      <button
                        @click="saveStudentProfile"
                        :disabled="isSavingProfile"
                        class="btn-save-pref"
                      >
                        {{ isSavingProfile ? '저장 중...' : '저장' }}
                      </button>
                    </div>
                  </div>
                  <input
                    v-model="studentProfile.pref_major_2"
                    @blur="autoSaveStudentProfile"
                    placeholder=""
                    class="pref-input"
                  />
                </div>
              </div>

              <div class="pref-grid-row three-cols">
                <div class="pref-field-group">
                  <label class="pref-label">
                    <span class="rank-badge dislike">기피 학과</span>

                  </label>
                  <input
                    v-model="studentProfile.dislike_major"
                    @blur="autoSaveStudentProfile"
                    placeholder=""
                    class="pref-input dislike-input"
                  />
                </div>
                <div class="pref-field-group">
                  <label class="pref-label">
                    <span class="rank-badge spec">토익 점수</span>

                  </label>
                  <input
                    v-model="studentProfile.toeic_score"
                    @blur="autoSaveStudentProfile"
                    placeholder=""
                    class="pref-input"
                  />
                </div>
                <div class="pref-field-group">
                  <label class="pref-label">
                    <span class="rank-badge spec">학점 ( /4.5)</span>

                  </label>
                  <input
                    v-model="studentProfile.gpa_score"
                    @blur="autoSaveStudentProfile"
                    placeholder=""
                    class="pref-input"
                  />
                </div>
              </div>
            </div>
          </div>

          <!-- 📝 학생별 특이사항 및 상담 비고 카드 -->
          <div class="student-note-card">
            <div class="note-card-header">
              <div class="note-title-wrap">
                <span class="note-icon"><FileEdit :size="15" :stroke-width="2" /></span>
                <span class="note-title">{{ selectedStudent }} 특이사항 & 비고</span>
              </div>
              <div class="note-actions">
                <span v-if="noteSaveMsg" class="note-save-status">{{ noteSaveMsg }}</span>
                <button
                  @click="saveStudentNote"
                  :disabled="isSavingNote"
                  class="btn-save-note"
                >
                  {{ isSavingNote ? '저장 중...' : (savedStudentNote ? '메모 수정 저장' : '메모 저장') }}
                </button>
              </div>
            </div>
            <div class="note-card-body">
              <textarea
                v-model="studentNoteText"
                @blur="autoSaveStudentNote"
                placeholder="학생 상담 메모를 입력하세요 (포커스를 벗어나면 자동으로 안전하게 저장됩니다)"
                rows="2"
                class="student-note-textarea"
              ></textarea>
            </div>
          </div>

          <!-- 📌 [요청 1 & 3] 저장된 메모를 비고 밑에 따로 띄움 + 메모 삭제 기능 -->
          <div class="saved-memo-card">
            <div class="saved-memo-header">
              <div class="saved-memo-title-wrap">
                <span class="saved-icon"><Pin :size="15" :stroke-width="2" /></span>
                <span class="saved-title">저장된 메모</span>
                <span v-if="savedNoteUpdatedAt" class="saved-date">({{ savedNoteUpdatedAt }} 기준)</span>
              </div>
              <div style="display: flex; gap: 6px;">
                <button
                  v-if="savedStudentNote && savedStudentNote.trim() && studentNoteText !== savedStudentNote"
                  @click="studentNoteText = savedStudentNote"
                  class="btn-reload-memo"
                  title="입력창을 기존 저장된 메모 내용으로 되돌립니다"
                >
                  원래대로
                </button>
                <button
                  v-if="savedStudentNote && savedStudentNote.trim()"
                  @click="deleteSavedNote"
                  :disabled="isDeletingNote"
                  class="btn-delete-memo"
                  title="저장된 메모 삭제"
                >
                  {{ isDeletingNote ? '삭제 중...' : '메모 삭제' }}
                </button>
              </div>
            </div>
            <div class="saved-memo-body">
              <div v-if="savedStudentNote && savedStudentNote.trim()" class="saved-memo-text">
                {{ savedStudentNote }}
              </div>
              <div v-else class="saved-memo-empty">
                저장된 메모가 없습니다. 위의 비고란에 메모를 작성하고 저장해보세요.
              </div>
            </div>
          </div>

          <!-- 🚨 2026 모집요강 미선발 학과 감지 경고 배너 -->
          <div v-if="closedApplicationsCount > 0" class="closed-apps-alert-box">
            <div class="alert-icon-col">🚨</div>
            <div class="alert-content-col">
              <div class="alert-title">
                2026 모집요강 기준 <strong>미선발 학과 {{ closedApplicationsCount }}건 감지</strong>
              </div>
              <div class="alert-desc">
                요강 발표 전 사전 담아둔 학과 중 올해 선발인원이 없습니다. <strong>[학과 변경 ➔]</strong>을 눌러 다른 학과로 변경해주세요.
              </div>
            </div>
          </div>

          <!-- ⚠️ 지원 구분(일반/학사 등) 전형 정원 0명 학과 감지 경고 배너 -->
          <div v-if="trackMismatchApplicationsCount > 0" class="track-mismatch-alert-box">
            <div class="alert-icon-col warn">
              <AlertTriangle :size="18" :stroke-width="2.1" />
            </div>
            <div class="alert-content-col">
              <div class="alert-title">
                지원 전형 정원 없음 <strong>{{ trackMismatchApplicationsCount }}건</strong> 감지
              </div>
              <div class="alert-desc">
                선택한 전형({{ studentProfile.track }}) 기준 모집인원이 0명인 학과입니다. <strong>[학과 변경 ➔]</strong> 또는 전형 뱃지를 눌러 조정해주세요.
              </div>
            </div>
          </div>

          <!-- 담긴 원서 목록 (상향/하향 분할 및 통합형 한칸 매트릭스) -->
          <div v-if="studentApplications.length > 0" class="app-cards-top-bar">
            <span class="app-cards-subtitle">
              담긴 원서 목록 (총 {{ studentApplications.length }}개교)
            </span>
            <button
              @click="openPrintModal"
              class="btn-print-mini-action"
              title="지원 대학:학과 리스트 PNG 저장 및 인쇄"
            >
              <Printer :size="12" :stroke-width="2" />
              <span>PNG 저장 · 인쇄</span>
            </button>
          </div>

          <div v-if="studentApplications.length === 0" class="empty-list-box">
            아직 추가된 지원 대학이 없습니다.<br>좌측에서 대학과 학과를 클릭해 바로 담아보세요.
          </div>

          <div v-else class="app-matrix-container">
            <!-- 상단 열 헤더: 화살표 아이콘 및 개수 -->
            <div class="matrix-column-headers">
              <div
                :class="['matrix-header-col', 'upward-col', { 'is-drag-over': dragOverTarget === 'upward' }]"
                @dragover="onDragOver($event, 'upward')"
                @dragleave="onDragLeave($event, 'upward')"
                @drop="onDrop($event, 'upward')"
              >
                <div class="header-col-title">
                  <ArrowUp :size="14" :stroke-width="2.4" class="header-col-icon up" />
                  <span class="column-count-chip up">{{ upwardApplications.length }}</span>
                </div>
              </div>

              <div
                :class="['matrix-header-col', 'downward-col', { 'is-drag-over': dragOverTarget === 'downward' }]"
                @dragover="onDragOver($event, 'downward')"
                @dragleave="onDragLeave($event, 'downward')"
                @drop="onDrop($event, 'downward')"
              >
                <div class="header-col-title">
                  <ArrowDown :size="14" :stroke-width="2.4" class="header-col-icon down" />
                  <span class="column-count-chip down">{{ downwardApplications.length }}</span>
                </div>
              </div>
            </div>

            <!-- 대학 순서대로 배치되는 원서 목록 행 -->
            <div class="matrix-rows-list">
              <div
                v-for="(app, idx) in sortedStudentApplications"
                :key="app.id"
                :class="['matrix-row-item', isUnifiedUniv(app.univ) ? 'unified-row' : 'split-row']"
              >
                <!-- 1. 상향/하향 구분 없이 한 칸 전체 너비로 나오는 학교들 -->
                <!-- (서강, 성균, 한양, 중앙, 경희, 외대, 시립대, 이화여대, 홍익, 항공대, 공학대, 한성대) -->
                <template v-if="isUnifiedUniv(app.univ)">
                  <div
                    :class="['app-card', 'unified-card', {
                      'is-closed-alert': app.is_closed,
                      'is-track-mismatch': isAppTrackMismatch(app),
                      'is-target-changing': changingAppTarget && changingAppTarget.id === app.id
                    }]"
                  >
                    <span class="card-idx">{{ idx + 1 }}</span>

                    <div class="card-main-content" @click="jumpToFormUniv(app.univ)" title="클릭 시 좌측에서 해당 대학 열기">
                        <div class="card-top-row">
                          <span class="card-univ-title">{{ app.univ }}</span>
                          <button
                            type="button"
                            :class="['tag-type-badge', getTypeBadgeClass(app.apply_type || studentProfile.track || '학사')]"
                            @click.stop="openTrackSelectModalFromApp(app)"
                            title="클릭 시 지원 전형 변경 (학사/일반/농어촌/특성화/기회균형)"
                          >
                            {{ app.apply_type || studentProfile.track || '학사' }}
                          </button>

                        <!-- 전형 결과 뱃지 -->
                        <span v-if="app.is_enrolled" class="status-tag enrolled">최종등록</span>
                        <span v-else-if="app.final_result === '최초합'" class="status-tag pass-first">최초합</span>
                        <span v-else-if="app.final_result === '추가합'" class="status-tag pass-add">추가합</span>
                        <span v-else-if="app.final_result === '예비'" class="status-tag waitlist">예비 {{ app.waitlist_no ? app.waitlist_no + '번' : '대기' }}</span>
                        <span v-else-if="app.stage1_result === '합격'" class="status-tag pass-stage1">1차합격</span>
                        <span v-else-if="app.stage1_result === '불합격' || app.final_result === '불합격'" class="status-tag fail">불합격</span>
                        <span v-else-if="app.is_closed" class="status-tag closed">26년 미선발</span>
                        <span v-else-if="isAppTrackMismatch(app)" class="status-tag track-mismatch">{{ (app.apply_type || studentProfile.track || '학사') }} 미선발</span>
                        <span v-else-if="!app.is_quota_released" class="status-tag pending">요강 대기</span>
                      </div>

                      <div class="card-major-row">
                        <span class="card-major-name" :class="{ 'is-closed': app.is_closed }">{{ formatMajorDisplay(app.major) }}</span>
                        <span
                          v-if="stealthPlacementMode === 2 && getPlacementRank(app.univ, app.major, '', app.apply_type || studentProfile.track || '학사')"
                          class="placement-rank-pill mini"
                          :title="getPlacementTooltip(getPlacementRank(app.univ, app.major, '', app.apply_type || studentProfile.track || '학사'))"
                        >
                          {{ getPlacementRank(app.univ, app.major, '', app.apply_type || studentProfile.track || '학사').rank_order }}위
                        </span>
                        <button
                          v-if="app.is_closed || isAppTrackMismatch(app)"
                          @click.stop="startChangeMajor(app)"
                          class="btn-change-major-pill"
                          title="선발 중인 다른 학과로 즉시 변경"
                        >
                          학과 변경 ➔
                        </button>
                      </div>

                      <div v-if="app.is_closed || !app.is_quota_released || isAppTrackMismatch(app)" class="card-meta-row">
                        <span v-if="app.is_closed" class="meta-warn">2026 선발인원 없음 (0명)</span>
                        <span v-else-if="isAppTrackMismatch(app)" class="meta-warn-amber">2026 {{ app.apply_type || studentProfile.track || '학사' }} 정원 0명</span>
                        <span v-else-if="!app.is_quota_released" class="meta-pending">2026 요강 발표 대기중</span>
                      </div>
                    </div>

                    <div class="card-side-actions">
                      <button
                        type="button"
                        @click.stop="handleRemoveApplication(app.id)"
                        class="btn-card-delete"
                        title="원서 삭제"
                      >
                        <X :size="13" :stroke-width="2.2" />
                      </button>
                    </div>
                  </div>
                </template>

                <!-- 2. 상향과 하향이 구분되어야 하는 학교들 -->
                <!-- (건국, 동국, 국민, 숭실, 세종, 단국, 광운, 명지, 가천, 인하, 아주, 경기 등) -->
                <template v-else>
                  <!-- 좌측: 상향 슬롯 -->
                  <div
                    :class="['split-slot', 'up-slot', { 'has-card': app.memo !== '하향' }]"
                    @dragover="onDragOver($event, 'upward')"
                    @dragleave="onDragLeave($event, 'upward')"
                    @drop="onDrop($event, 'upward')"
                  >
                    <div
                      v-if="app.memo !== '하향'"
                      :class="['app-card', 'split-card', {
                        'is-closed-alert': app.is_closed,
                        'is-track-mismatch': isAppTrackMismatch(app),
                        'is-target-changing': changingAppTarget && changingAppTarget.id === app.id,
                        'is-dragging': draggedAppId === app.id
                      }]"
                      draggable="true"
                      @dragstart="onDragStart($event, app)"
                      @dragend="onDragEnd"
                    >
                      <div class="card-drag-handle" title="드래그하여 하향(우측)으로 이동">
                        <GripVertical :size="13" :stroke-width="2" />
                      </div>
                      <span class="card-idx">{{ idx + 1 }}</span>

                      <div class="card-main-content" @click="jumpToFormUniv(app.univ)" title="클릭 시 좌측에서 해당 대학 열기">
                        <div class="card-top-row">
                          <span class="card-univ-title">{{ app.univ }}</span>
                          <button
                            type="button"
                            :class="['tag-type-badge', getTypeBadgeClass(app.apply_type || studentProfile.track || '학사')]"
                            @click.stop="openTrackSelectModalFromApp(app)"
                            title="클릭 시 지원 전형 변경 (학사/일반/농어촌/특성화/기회균형)"
                          >
                            {{ app.apply_type || studentProfile.track || '학사' }}
                          </button>

                          <!-- 전형 결과 뱃지 -->
                          <span v-if="app.is_enrolled" class="status-tag enrolled">최종등록</span>
                          <span v-else-if="app.final_result === '최초합'" class="status-tag pass-first">최초합</span>
                          <span v-else-if="app.final_result === '추가합'" class="status-tag pass-add">추가합</span>
                          <span v-else-if="app.final_result === '예비'" class="status-tag waitlist">예비 {{ app.waitlist_no ? app.waitlist_no + '번' : '대기' }}</span>
                          <span v-else-if="app.stage1_result === '합격'" class="status-tag pass-stage1">1차합격</span>
                          <span v-else-if="app.stage1_result === '불합격' || app.final_result === '불합격'" class="status-tag fail">불합격</span>
                          <span v-else-if="app.is_closed" class="status-tag closed">26년 미선발</span>
                          <span v-else-if="isAppTrackMismatch(app)" class="status-tag track-mismatch">{{ (app.apply_type || studentProfile.track || '학사') }} 미선발</span>
                          <span v-else-if="!app.is_quota_released" class="status-tag pending">요강 대기</span>
                        </div>

                        <div class="card-major-row">
                          <span class="card-major-name" :class="{ 'is-closed': app.is_closed }">{{ formatMajorDisplay(app.major) }}</span>
                          <span
                            v-if="stealthPlacementMode === 2 && getPlacementRank(app.univ, app.major, '', app.apply_type || studentProfile.track || '학사')"
                            class="placement-rank-pill mini"
                            :title="getPlacementTooltip(getPlacementRank(app.univ, app.major, '', app.apply_type || studentProfile.track || '학사'))"
                          >
                            {{ getPlacementRank(app.univ, app.major, '', app.apply_type || studentProfile.track || '학사').rank_order }}위
                          </span>
                          <button
                            v-if="app.is_closed || isAppTrackMismatch(app)"
                            @click.stop="startChangeMajor(app)"
                            class="btn-change-major-pill"
                            title="선발 중인 다른 학과로 즉시 변경"
                          >
                            학과 변경 ➔
                          </button>
                        </div>

                        <div v-if="app.is_closed || !app.is_quota_released || isAppTrackMismatch(app)" class="card-meta-row">
                          <span v-if="app.is_closed" class="meta-warn">2026 선발인원 없음 (0명)</span>
                          <span v-else-if="isAppTrackMismatch(app)" class="meta-warn-amber">2026 {{ app.apply_type || studentProfile.track || '학사' }} 정원 0명</span>
                          <span v-else-if="!app.is_quota_released" class="meta-pending">2026 요강 발표 대기중</span>
                        </div>
                      </div>

                      <div class="card-side-actions">
                        <button
                          type="button"
                          @click.stop="toggleAppTier(app)"
                          class="btn-card-shift"
                          title="하향(우측)으로 이동"
                        >
                          <ArrowRight :size="13" :stroke-width="2.2" />
                        </button>
                        <button
                          type="button"
                          @click.stop="handleRemoveApplication(app.id)"
                          class="btn-card-delete"
                          title="원서 삭제"
                        >
                          <X :size="13" :stroke-width="2.2" />
                        </button>
                      </div>
                    </div>

                    <!-- 하향으로 지정되어 좌측이 빈 경우: 클릭 시 상향으로 이동 가능한 빈 슬롯 -->
                    <div
                      v-else
                      class="empty-tier-slot"
                      @click="moveAppToTier(app, 'upward')"
                      title="클릭 시 상향(좌측)으로 이동"
                    ></div>
                  </div>

                  <!-- 우측: 하향 슬롯 -->
                  <div
                    :class="['split-slot', 'down-slot', { 'has-card': app.memo === '하향' }]"
                    @dragover="onDragOver($event, 'downward')"
                    @dragleave="onDragLeave($event, 'downward')"
                    @drop="onDrop($event, 'downward')"
                  >
                    <div
                      v-if="app.memo === '하향'"
                      :class="['app-card', 'split-card', {
                        'is-closed-alert': app.is_closed,
                        'is-track-mismatch': isAppTrackMismatch(app),
                        'is-target-changing': changingAppTarget && changingAppTarget.id === app.id,
                        'is-dragging': draggedAppId === app.id
                      }]"
                      draggable="true"
                      @dragstart="onDragStart($event, app)"
                      @dragend="onDragEnd"
                    >
                      <div class="card-drag-handle" title="드래그하여 상향(좌측)으로 이동">
                        <GripVertical :size="13" :stroke-width="2" />
                      </div>
                      <span class="card-idx">{{ idx + 1 }}</span>

                      <div class="card-main-content" @click="jumpToFormUniv(app.univ)" title="클릭 시 좌측에서 해당 대학 열기">
                        <div class="card-top-row">
                          <span class="card-univ-title">{{ app.univ }}</span>
                          <button
                            type="button"
                            :class="['tag-type-badge', getTypeBadgeClass(app.apply_type || studentProfile.track || '학사')]"
                            @click.stop="openTrackSelectModalFromApp(app)"
                            title="클릭 시 지원 전형 변경 (학사/일반/농어촌/특성화/기회균형)"
                          >
                            {{ app.apply_type || studentProfile.track || '학사' }}
                          </button>

                          <!-- 전형 결과 뱃지 -->
                          <span v-if="app.is_enrolled" class="status-tag enrolled">최종등록</span>
                          <span v-else-if="app.final_result === '최초합'" class="status-tag pass-first">최초합</span>
                          <span v-else-if="app.final_result === '추가합'" class="status-tag pass-add">추가합</span>
                          <span v-else-if="app.final_result === '예비'" class="status-tag waitlist">예비 {{ app.waitlist_no ? app.waitlist_no + '번' : '대기' }}</span>
                          <span v-else-if="app.stage1_result === '합격'" class="status-tag pass-stage1">1차합격</span>
                          <span v-else-if="app.stage1_result === '불합격' || app.final_result === '불합격'" class="status-tag fail">불합격</span>
                          <span v-else-if="app.is_closed" class="status-tag closed">26년 미선발</span>
                          <span v-else-if="isAppTrackMismatch(app)" class="status-tag track-mismatch">{{ (app.apply_type || studentProfile.track || '학사') }} 미선발</span>
                          <span v-else-if="!app.is_quota_released" class="status-tag pending">요강 대기</span>
                        </div>

                        <div class="card-major-row">
                          <span class="card-major-name" :class="{ 'is-closed': app.is_closed }">{{ formatMajorDisplay(app.major) }}</span>
                          <span
                            v-if="stealthPlacementMode === 2 && getPlacementRank(app.univ, app.major, '', app.apply_type || studentProfile.track || '학사')"
                            class="placement-rank-pill mini"
                            :title="getPlacementTooltip(getPlacementRank(app.univ, app.major, '', app.apply_type || studentProfile.track || '학사'))"
                          >
                            {{ getPlacementRank(app.univ, app.major, '', app.apply_type || studentProfile.track || '학사').rank_order }}위
                          </span>
                          <button
                            v-if="app.is_closed || isAppTrackMismatch(app)"
                            @click.stop="startChangeMajor(app)"
                            class="btn-change-major-pill"
                            title="선발 중인 다른 학과로 즉시 변경"
                          >
                            학과 변경 ➔
                          </button>
                        </div>

                        <div v-if="app.is_closed || !app.is_quota_released || isAppTrackMismatch(app)" class="card-meta-row">
                          <span v-if="app.is_closed" class="meta-warn">2026 선발인원 없음 (0명)</span>
                          <span v-else-if="isAppTrackMismatch(app)" class="meta-warn-amber">2026 {{ app.apply_type || studentProfile.track || '학사' }} 정원 0명</span>
                          <span v-else-if="!app.is_quota_released" class="meta-pending">2026 요강 발표 대기중</span>
                        </div>
                      </div>

                      <div class="card-side-actions">
                        <button
                          type="button"
                          @click.stop="toggleAppTier(app)"
                          class="btn-card-shift"
                          title="상향(좌측)으로 이동"
                        >
                          <ArrowLeft :size="13" :stroke-width="2.2" />
                        </button>
                        <button
                          type="button"
                          @click.stop="handleRemoveApplication(app.id)"
                          class="btn-card-delete"
                          title="원서 삭제"
                        >
                          <X :size="13" :stroke-width="2.2" />
                        </button>
                      </div>
                    </div>

                    <!-- 상향으로 지정되어 우측이 빈 경우: 클릭 시 하향으로 이동 가능한 빈 슬롯 -->
                    <div
                      v-else
                      class="empty-tier-slot"
                      @click="moveAppToTier(app, 'downward')"
                      title="클릭 시 하향(우측)으로 이동"
                    ></div>
                  </div>
                </template>
              </div>
            </div>
          </div>

          <!-- 💡 응시한 월별 성적 기반 지난 합격생 진학 대학 추천 섹션 -->
          <div class="similar-seniors-section">
            <div class="similar-header">
              <div class="similar-title-wrap">
                <span class="similar-icon"><Sparkles :size="16" :stroke-width="2" /></span>
                <h4 class="similar-title">성적 유사 지난 합격생 진학 대학</h4>
                <span class="similar-badge">
                  {{ (similarSeniorsTarget ? similarSeniorsTarget.is_natural : studentScoreData?.is_natural) ? '자연계열 지난 합격생' : '인문계열 지난 합격생' }} 매칭
                </span>
              </div>
            </div>

            <div v-if="similarSeniorsTarget" class="similar-target-bar">
              <span v-if="similarSeniorsTarget.test_count > 0">
                기준: <strong>{{ similarSeniorsTarget.test_count }}회</strong> 응시
                <template v-if="similarSeniorsTarget.tested_months && similarSeniorsTarget.tested_months.length">
                  ({{ similarSeniorsTarget.tested_months.join(', ') }}월 시험 기준)
                </template>
                · 평균 영 <strong>{{ similarSeniorsTarget.avg_eng }}점</strong>
                <span v-if="similarSeniorsTarget.is_natural && similarSeniorsTarget.avg_math"> / 수 <strong>{{ similarSeniorsTarget.avg_math }}점</strong></span>
              </span>
              <span v-else>
                기준: <strong>모의고사 미응시</strong> ({{ (similarSeniorsTarget.is_natural ?? studentScoreData?.is_natural) ? '자연계열' : '인문계열' }} 지난 합격생 추천 현황)
              </span>
            </div>

            <div v-if="isLoadingSimilar" class="similar-loading">
              유사 성적 지난 합격생 진학 데이터를 분석 중입니다...
            </div>
            <div v-else-if="similarSeniorsList.length === 0" class="similar-empty">
              비교할 수 있는 모의고사 성적 데이터가 아직 없습니다.
            </div>
            <div v-else class="similar-cards-grid">
              <div
                v-for="(s, idx) in similarSeniorsList"
                :key="idx"
                class="similar-card"
              >
                <div class="similar-card-top">
                  <div class="senior-info-pill">
                    <span class="senior-yr">{{ s.year }}'</span>
                    <span class="senior-nm">{{ s.student_name || s.senior_name }}</span>
                    <span :class="['senior-apply-badge', s.apply_type === '학사' ? 'bac' : 'gen']">
                      {{ s.apply_type || '일반' }}
                    </span>
                  </div>
                  <span class="senior-spec">
                    {{ s.test_count }}회 응시 · 영 {{ s.avg_eng }}<span v-if="s.avg_math"> / 수 {{ s.avg_math }}</span>
                  </span>
                </div>

                <div class="similar-card-dest" @click="jumpToFormUniv(s.univ)" :title="`${s.univ} 학과 탐색하기`">
                  <span class="dest-univ">{{ s.univ }}</span>
                  <span class="dest-major">{{ s.major }}</span>
                </div>

                <div class="similar-card-action">
                  <button
                    :class="['btn-add-similar', { added: isMajorApplied(s.univ, s.major) }]"
                    @click.stop="quickApplySimilar(s.univ, s.major)"
                  >
                    {{ isMajorApplied(s.univ, s.major) ? '담김 ✓' : '+ 내 원서에 담기' }}
                  </button>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
    <!-- 🔐 1단계: 카드 바깥 왼쪽 빈 여백에 연한 회색 학과명만 조용히 표시 (본문 모집요강 순서는 그대로 유지) -->
    <div
      v-if="currentTab === 'student' && stealthPlacementMode === 1"
      class="stealth-gutter-panel"
    >
      <div class="sg-head">
        <span class="sg-univ">{{ cleanUnivForMatching(formUniv) }}</span>
        <div class="sg-track-switch">
          <button
            type="button"
            :class="['sg-track-btn', { active: placementApplyType === '학사' }]"
            @click="setPlacementApplyType('학사')"
          >학사</button>
          <button
            type="button"
            :class="['sg-track-btn', { active: placementApplyType === '일반' }]"
            @click="setPlacementApplyType('일반')"
          >일반</button>
        </div>
      </div>

      <div
        v-if="(formDeptFilter === 'ALL' || formDeptFilter === '인문') && currentUnivPlacementGutter.hum.length > 0"
        class="sg-group"
      >
        <div class="sg-dept-lbl">인문</div>
        <div
          v-for="row in currentUnivPlacementGutter.hum"
          :key="`sg-hum-${row.rank_order}`"
          class="sg-major-item"
        >{{ row.text }}</div>
      </div>

      <div
        v-if="(formDeptFilter === 'ALL' || formDeptFilter === '자연') && currentUnivPlacementGutter.nat.length > 0"
        class="sg-group"
      >
        <div class="sg-dept-lbl">자연</div>
        <div
          v-for="row in currentUnivPlacementGutter.nat"
          :key="`sg-nat-${row.rank_order}`"
          class="sg-major-item"
        >{{ row.text }}</div>
      </div>
    </div>

    <!-- 🔄 원서 삭제 실행 취소(Undo) 스낵바 토스트 -->
    <transition name="toast-fade">
      <div v-if="undoToast.show" class="undo-toast-snackbar">
        <span class="undo-toast-msg">{{ undoToast.message }}</span>
        <button type="button" @click="undoRemoveApplication" class="btn-undo-action">실행 취소 (Undo)</button>
        <button type="button" @click="undoToast.show = false" class="btn-undo-close" title="닫기">✕</button>
      </div>
    </transition>
  </div>

  <!-- 🖨️ 지원 대학:학과 리스트 출력 및 PNG 저장 모달 (인쇄 시 .strategy-container 숨김 영향 받지 않도록 바깥 배치) -->
  <div
    v-if="showPrintSlipModal"
    class="modal-backdrop slip-modal-backdrop"
    @click.self="closePrintModal"
  >
    <div class="modal-box slip-modal-box">
      <div class="modal-header slip-modal-header">
        <div class="slip-modal-title-wrap">
          <span class="slip-header-icon"><Printer :size="20" :stroke-width="1.8" /></span>
          <div>
            <h3>지원 대학 · 학과 리스트 출력 및 PNG 저장</h3>
            <p class="slip-header-sub">
              서강대 ~ 서울여대 순서대로 정렬된 <strong>{{ selectedStudent }}</strong> 학생의 원서 지원표입니다.
            </p>
          </div>
        </div>
        <button @click="closePrintModal" class="close-btn">&times;</button>
      </div>

      <!-- 옵션 컨트롤 툴바 -->
      <div class="slip-modal-toolbar">
        <div class="toolbar-group">
          <label class="toolbar-label">출력 범위:</label>
          <div class="toolbar-toggle-btns">
            <button
              type="button"
              :class="['toggle-btn', { active: printViewMode === 'applied' }]"
              @click="printViewMode = 'applied'"
            >
              지원 대학만 ({{ studentApplications.length }}개교)
            </button>
            <button
              type="button"
              :class="['toggle-btn', { active: printViewMode === 'all25' }]"
              @click="printViewMode = 'all25'"
            >
              주요 대학 전체 양식 ({{ TARGET_UNIV_ORDER_LIST.length }}개교)
            </button>
          </div>
        </div>
      </div>

      <div class="modal-body slip-modal-body">
        <!-- 복사 완료 피드백 알림 -->
        <div v-if="copySlipSuccess" class="copy-success-alert">
          {{ copySlipSuccess }}
        </div>

        <!-- 실제 인쇄 및 화면에 표시되는 상담표 시트 (Canvas 및 window.print 타겟) -->
        <div class="slip-print-container">
          <div class="print-slip-sheet" id="printSlipSheet">
            <!-- 슬립 상단 헤더 -->
            <div class="slip-header">
              <div class="slip-top-line">
                <span class="slip-category-pill">2026학년도 편입학 원서접수 상담표</span>
                <span class="slip-today-date">출력일자: {{ todayFormattedStr }}</span>
              </div>
              <h2 class="slip-sheet-title">지원 대학 · 학과 리스트</h2>
              <div class="slip-meta-cards">
                <div class="slip-meta-item">
                  <span class="lbl">학생 이름</span>
                  <strong class="val student">{{ selectedStudent }}</strong>
                </div>
                <div class="slip-meta-item">
                  <span class="lbl">지원 대학 수</span>
                  <strong class="val count">{{ studentApplications.length }}개교</strong>
                </div>
                <div class="slip-meta-item" v-if="studentProfile && studentProfile.pref_major_1">
                  <span class="lbl">1순위 희망</span>
                  <span class="val">{{ studentProfile.pref_major_1 }}</span>
                </div>
                <div class="slip-meta-item" v-if="studentProfile && studentProfile.pref_major_2">
                  <span class="lbl">2순위 희망</span>
                  <span class="val">{{ studentProfile.pref_major_2 }}</span>
                </div>
              </div>
            </div>

            <!-- 지원 대학 : 지원 학과 리스트 테이블 -->
            <div class="slip-table-wrap">
              <table class="slip-table">
                <thead>
                  <tr>
                    <th class="th-num">No.</th>
                    <th class="th-univ">지원 학교</th>
                    <th class="th-sep"></th>
                    <th class="th-major">지원 학과</th>
                  </tr>
                </thead>
                <tbody>
                  <tr
                    v-for="(row, idx) in printDisplayList"
                    :key="row.id"
                    :class="['slip-row', { 'row-empty': !row.isApplied }]"
                  >
                    <td class="td-num">{{ String(idx + 1).padStart(2, '0') }}</td>
                    <td class="td-univ">
                      <strong>{{ row.displayUniv }}</strong>
                    </td>
                    <td class="td-sep">:</td>
                    <td class="td-major">
                      <span :class="['major-name', { 'applied-txt': row.isApplied, 'unapplied-txt': !row.isApplied, 'closed-app-txt': row.is_closed }]">
                        {{ row.displayMajor }}
                      </span>
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>

            <!-- 슬립 하단 안내 문구 -->
            <div class="slip-footer">
              <div class="slip-footer-left">
                <span>※ 본 문서는 편입학 상담 및 원서 지원용 참고 자료입니다.</span>
                <span>※ 접수 전 각 대학별 세부 전형일정 및 공식 모집요강을 반드시 확인하시기 바랍니다.</span>
              </div>
              <div class="slip-footer-brand">
                ScoreFinder 원서 전략
              </div>
            </div>
          </div>
        </div>
      </div>

      <div class="modal-footer slip-modal-footer">
        <div class="footer-left-info">
          <span class="info-tip" style="display: flex; align-items: center; gap: 6px;">
            <Info :size="14" :stroke-width="2" />
            <span>PNG 이미지를 저장하거나 출력하여 학생 상담 및 원서 접수 시 활용하세요.</span>
          </span>
        </div>
        <div class="footer-right-actions">
          <button @click="copyTextList" class="btn-slip-action text" title="카카오톡 전송용 텍스트 복사">
            <MessageSquare :size="13" :stroke-width="2" />
            <span>텍스트 복사</span>
          </button>
          <button @click="copySlipToClipboard" class="btn-slip-action copy" title="클립보드에 이미지 복사 (Ctrl+V)">
            <Copy :size="13" :stroke-width="2" />
            <span>이미지 복사</span>
          </button>
          <button @click="printSlip" class="btn-slip-action print" title="브라우저 인쇄">
            <Printer :size="13" :stroke-width="2" />
            <span>프린트 (인쇄)</span>
          </button>
          <button @click="downloadSlipAsPNG" class="btn-slip-action primary" title="고화질 PNG 이미지 파일로 다운로드">
            <Download :size="13" :stroke-width="2" />
            <span>PNG 이미지 저장</span>
          </button>
        </div>
      </div>
    </div>
  </div>
  </div>
</template>

<script setup>
import { ref, computed, watch, onMounted, onActivated, onUnmounted, nextTick } from 'vue'
import {
  FileSpreadsheet,
  School,
  User,
  Upload,
  Download,
  Printer,
  Info,
  MessageSquare,
  Copy,
  Edit3,
  Archive,
  ClipboardList,
  FileEdit,
  Pin,
  Sparkles,
  GripVertical,
  ArrowUp,
  ArrowDown,
  ArrowLeft,
  ArrowRight,
  X,
  Search,
  CheckCircle2,
  Building2,
  GraduationCap,
  AlertTriangle,
  ArrowLeftRight,
  Calendar,
  ChevronLeft,
  ChevronRight,
  ChevronDown,
  Check
} from 'lucide-vue-next'
import { RECRUIT_GUIDES_2027 } from '../data/recruitGuides2027'

const props = defineProps({
  initialTab: {
    type: String,
    default: 'univ'
  },
  initialStudent: {
    type: String,
    default: ''
  }
})

const currentTab = ref(props.initialTab === 'student' ? 'student' : 'univ')

// 지원 전형 선택 모달 상태 (특성화 / 농어촌 / 기회균형 등)
const showTrackSelectModal = ref(false)
const trackSelectTarget = ref(null)

const API_BASE = (typeof window !== 'undefined' && (window.location.hostname === 'localhost' || window.location.hostname === '127.0.0.1'))
  ? 'http://127.0.0.1:8000'
  : 'https://peer-score-finder.onrender.com'

// 메모리 캐시 (대학 전환 즉시 로딩용)
const deptCache = {}
const deptPromiseCache = {}
const eligCache = {}

const isInitialLoading = ref(true)
const isLoadingDepts = ref(false)

// 1. 대학 목록 및 학과 현황 상태
const univList = ref([])
const univSearchKeyword = ref('')
const selectedUniv = ref('가천대학교')
const deptFilter = ref('ALL')
const departmentRows = ref([])

const KAU_INTEGRATED_SUBMAJORS = {
  '공과대학': '우주공학전공 · 항공공학전공 · 기계공학전공 · 항공MRO전공 · 우주항공 신소재전공 · 반도체 신소재전공',
  'AI융합대학': '인공지능전공 · 컴퓨터공학전공 · 반도체시스템전공 · 전자 및 항공전자전공 · AI융합 ICT전공',
  '항공·경영대학': '항공교통전공 · 물류전공 · 경영전공 · 항공경영전공'
}

function getKauIntegratedSubMajors(univ, major) {
  if (!univ || !univ.includes('항공') || !major) return ''
  return KAU_INTEGRATED_SUBMAJORS[major] || ''
}

const EMPTY_DEPT_STATS = Object.freeze({ combined: [], total: 0, bac: 0, gen: 0, spe: 0, rural: 0 })

const deptStatsMap = computed(() => {
  const map = new Map()
  const addDept = (dept) => {
    if (!dept || map.has(dept)) return
    const direct = Array.isArray(dept.applicants) ? dept.applicants : []
    const sub = Array.isArray(dept.sub_group_applicants) ? dept.sub_group_applicants : []
    const combined = sub.length === 0 ? direct : (direct.length === 0 ? sub : [...direct, ...sub])
    let bac = 0
    let gen = 0
    let spe = 0
    let rural = 0
    for (let i = 0; i < combined.length; i++) {
      const t = combined[i].type
      if (t === '학사') bac++
      else if (t === '일반') gen++
      else if (t === '특성화' || t === '재직자') spe++
      else if (t === '농어촌') rural++
    }
    map.set(dept, { combined, total: combined.length, bac, gen, spe, rural })
  }
  departmentRows.value.forEach(addDept)
  formMajorList.value.forEach(addDept)
  return map
})

function getDeptStats(dept) {
  if (!dept) return EMPTY_DEPT_STATS
  const cached = deptStatsMap.value.get(dept)
  if (cached) return cached
  const direct = Array.isArray(dept.applicants) ? dept.applicants : []
  const sub = Array.isArray(dept.sub_group_applicants) ? dept.sub_group_applicants : []
  const combined = sub.length === 0 ? direct : (direct.length === 0 ? sub : [...direct, ...sub])
  let bac = 0
  let gen = 0
  let spe = 0
  let rural = 0
  for (let i = 0; i < combined.length; i++) {
    const t = combined[i].type
    if (t === '학사') bac++
    else if (t === '일반') gen++
    else if (t === '특성화' || t === '재직자') spe++
    else if (t === '농어촌') rural++
  }
  return { combined, total: combined.length, bac, gen, spe, rural }
}

function getCombinedApplicants(dept) {
  return getDeptStats(dept).combined
}

function isKyonggiColGroup(univ, college, groupObj) {
  return Boolean(
    univ &&
    univ.includes('경기') &&
    college &&
    college !== '학과별 개별선발' &&
    (groupObj?.bachelor_group_quota || 0) > 0 &&
    !(groupObj?.general_group_quota > 0)
  )
}

function isKyonggiCollegeBacSubMajor(d) {
  return Boolean(
    d &&
    d.univ &&
    d.univ.includes('경기') &&
    d.college &&
    d.college !== '학과별 개별선발' &&
    (d.bachelor_group_quota || 0) > 0 &&
    !(d.bac > 0) &&
    !(d.general_group_quota > 0)
  )
}

function getCollegeApplicantTooltip(group) {
  const apps = Array.isArray(group?.college_applicants) ? group.college_applicants : []
  if (apps.length === 0) return ''
  return apps
    .map(a => `${a.student_name}(${a.type || '학사'})`)
    .join(', ')
}

function getCollegeBacTarget(group) {
  const firstDept = group?.majors?.[0]?.dept || '인문'
  return {
    id: `college-${formUniv.value}-${group.college}`,
    univ: formUniv.value,
    dept: firstDept,
    major: group.college,
    gen: 0,
    bac: group?.bachelor_group_quota || 0,
    spe: 0,
    rural: 0,
    opp: 0,
    worker: 0,
    college: group.college,
    general_group_quota: 0,
    bachelor_group_quota: 0,
    is_college_bac_unit: true,
    is_closed: false
  }
}

async function handleCollegeBacClick(group) {
  if (!group || !group.college) return
  const target = getCollegeBacTarget(group)
  if (changingAppTarget.value) {
    await toggleApplication(target)
    return
  }
  await applyWithSpecificType(target, '학사')
}

const TRACK_GROUP_TONE_MAP = {
  '인문사회계열': 'tg-tone-indigo',
  '경상호텔관광계열': 'tg-tone-teal',
  '자연생명계열': 'tg-tone-amber',
  'IT계열': 'tg-tone-violet',
  '공과계열': 'tg-tone-sky'
}

function getTrackGroupToneClass(tgName) {
  if (!tgName) return ''
  if (TRACK_GROUP_TONE_MAP[tgName]) return TRACK_GROUP_TONE_MAP[tgName]
  let sum = 0
  for (let i = 0; i < tgName.length; i++) sum += tgName.charCodeAt(i)
  const tones = ['tg-tone-indigo', 'tg-tone-teal', 'tg-tone-amber', 'tg-tone-violet', 'tg-tone-sky']
  return tones[sum % tones.length]
}

function buildTrackGroupedSections(integratedRows, collegeGroups, hasTrackGroupUniv, collegeTrackMap, groupColKey = 'collegeName', fallbackKw = '') {
  if (!hasTrackGroupUniv) {
    return [{
      key: 'all-colleges',
      trackGroupName: null,
      trackGroupRow: null,
      tgToneClass: '',
      colleges: collegeGroups
    }]
  }

  const integratedMap = new Map()
  integratedRows.forEach(intRow => {
    const gName = (intRow.track_group || String(intRow.major || '').replace(/\(통합\)$/g, '')).trim()
    if (gName && !integratedMap.has(gName)) {
      integratedMap.set(gName, intRow)
    }
  })

  const sections = []
  const sectionByTg = new Map()
  const usedTgs = new Set()

  collegeGroups.forEach(g => {
    const colName = g[groupColKey] || g.college || '기타'
    const items = g.items || g.majors || []
    const tgName = items.find(it => !!it.track_group)?.track_group || collegeTrackMap.get(colName) || null

    if (tgName) {
      usedTgs.add(tgName)
      let sec = sectionByTg.get(tgName)
      if (!sec) {
        sec = {
          key: `tg-${tgName}`,
          trackGroupName: tgName,
          trackGroupRow: integratedMap.get(tgName) || null,
          tgToneClass: getTrackGroupToneClass(tgName),
          colleges: []
        }
        sectionByTg.set(tgName, sec)
        sections.push(sec)
      }
      sec.colleges.push(g)
    } else {
      sections.push({
        key: `col-${colName}`,
        trackGroupName: null,
        trackGroupRow: null,
        tgToneClass: '',
        colleges: [g]
      })
    }
  })

  // 검색어 등이 계열명만 일치해 하위 학과가 비어 있는 경우에도 계열 행 노출
  integratedMap.forEach((intRow, tgName) => {
    if (usedTgs.has(tgName)) return
    const matchesKw = !fallbackKw ||
      tgName.toLowerCase().includes(fallbackKw) ||
      String(intRow.major || '').toLowerCase().includes(fallbackKw)
    if (matchesKw) {
      sections.push({
        key: `tg-only-${tgName}`,
        trackGroupName: tgName,
        trackGroupRow: intRow,
        tgToneClass: getTrackGroupToneClass(tgName),
        colleges: []
      })
    }
  })

  return sections
}

// 최신 2026/2027 모집요강 등록 대학 상태 및 판별 함수
const newUnivList = ref([])
const newUnivSet = ref(new Set())
const univFilterMode = ref('ALL') // 'ALL' 또는 'NEW'

function cleanUnivForMatching(name) {
  if (!name) return ''
  return String(name).replace(/\(.*?\)/g, '').replace(/대학교|대학/g, '').trim()
}

const newUnivNormalizedSet = computed(() => {
  const s = new Set()
  for (const nu of newUnivSet.value) {
    s.add(nu)
    const c = cleanUnivForMatching(nu)
    if (c) s.add(c)
  }
  return s
})

function isNewQuotaUniv(univName) {
  if (!univName) return false
  const set = newUnivNormalizedSet.value
  if (set.has(univName)) return true
  const cTarget = cleanUnivForMatching(univName)
  return Boolean(cTarget && set.has(cTarget))
}

// 학점은행제 지원자격 상태
const eligibilityText = ref('')
const eligibilityDraft = ref('')
const isEditingEligibility = ref(false)
const isSavingElig = ref(false)

// 2. 학생 목록 및 빠른 검색 상태
const studentList = ref([])
const studentSearch = ref('')
const selectedStudent = ref('')
const studentApplications = ref([])
const studentScoreData = ref(null)
let studentReqSeq = 0

// 3. 빠른 담기 패널 상태
const formUniv = ref('가천대학교')
const formMajorList = ref([])
const majorKeyword = ref('')
const formDeptFilter = ref('ALL')
const majorSearchInput = ref(null)
const isSavingApp = ref(false)

// 3-0. [신규] 전체 대학 학과 통합 검색 상태 (월말평가 점수 아래 독립 배치)
const globalKeyword = ref('')
const globalDeptFilter = ref('ALL')
const globalSearchResults = ref([])
const isSearchingGlobal = ref(false)
let globalSearchTimer = null
let globalSearchReqSeq = 0

// 3-0-1. 📅 주간 원서접수 마감 캘린더 상태 및 계산 (월말평가 점수 ↔ 대학·학과 검색 사이)
const CALENDAR_KST_OFFSET_MS = 9 * 3600000
const CALENDAR_WEEKDAYS_KO = ['일', '월', '화', '수', '목', '금', '토']
const calendarWeekOffset = ref(0)
const calendarEventType = ref('apply') // 'apply' | 'doc'
const calendarScope = ref('all') // 'all' | 'applied'
const isCalendarCollapsed = ref(false)
const calendarNowMs = ref(Date.now())
let calendarClockTimer = null

const CALENDAR_GROUP_TONE_MAP = {
  '서성한·이': 'tone-blue',
  '중경외시': 'tone-violet',
  '건동홍': 'tone-amber',
  '국숭세단': 'tone-teal',
  '광명·경기·인천': 'tone-sky',
  '여대': 'tone-rose',
  '기타 수도권': 'tone-peach'
}

const PARSED_CALENDAR_GUIDES = RECRUIT_GUIDES_2027.map((item, tierIndex) => {
  const parsedEvents = (item.scheduleEvents || [])
    .map(ev => ({
      type: ev.type,
      label: ev.label,
      startMs: Date.parse(ev.start),
      endMs: Date.parse(ev.end)
    }))
    .filter(ev => !Number.isNaN(ev.startMs) && !Number.isNaN(ev.endMs))

  return {
    id: item.id,
    univ: item.univ,
    group: item.group || '',
    colorTone: CALENDAR_GROUP_TONE_MAP[item.group] || 'tone-sky',
    portal: item.portal,
    applyPeriod: item.applyPeriod,
    docPeriod: item.docPeriod,
    tierIndex,
    parsedEvents
  }
})

function findMatchingUnivsForGuide(guideUniv, candidates) {
  if (!guideUniv || !candidates) return []
  const list = Array.isArray(candidates) ? candidates : Array.from(candidates)
  if (list.length === 0) return []

  const exact = list.filter(u => u === guideUniv)
  if (exact.length > 0) return exact

  const campusMatch = guideUniv.match(/^(.+?)\(([^)]+·[^)]+)\)$/)
  if (campusMatch) {
    const base = campusMatch[1].trim()
    const campuses = campusMatch[2].split('·').map(c => c.trim()).filter(Boolean)
    const matched = []
    for (const c of campuses) {
      const target = `${base}(${c})`
      const hit = list.find(u => u === target)
      if (hit) matched.push(hit)
    }
    if (matched.length > 0) return matched
  }

  if (!/\([^)]+\)/.test(guideUniv)) {
    const prefixMatches = list.filter(u => u === guideUniv || u.startsWith(`${guideUniv}(`))
    if (prefixMatches.length > 0) {
      return [...prefixMatches].sort((a, b) => {
        const aPref = a.includes('(서울)') || a.includes('(죽전)') ? 0 : 1
        const bPref = b.includes('(서울)') || b.includes('(죽전)') ? 0 : 1
        return aPref - bPref || a.localeCompare(b, 'ko')
      })
    }
  }
  return []
}

function formatGuideUnivShort(univName) {
  return String(univName || '')
    .replace('한국외국어대학교', '한국외대')
    .replace(/대학교/g, '대')
}

function toKstDayUtcMs(ms) {
  const d = new Date(ms + CALENDAR_KST_OFFSET_MS)
  return Date.UTC(d.getUTCFullYear(), d.getUTCMonth(), d.getUTCDate())
}

function formatKstClock(ms) {
  const d = new Date(ms + CALENDAR_KST_OFFSET_MS)
  const hh = d.getUTCHours()
  const mm = d.getUTCMinutes()
  if (hh === 23 && mm === 59) return ''
  return `${String(hh).padStart(2, '0')}:${String(mm).padStart(2, '0')}`
}

const weeklyCalendarData = computed(() => {
  const nowMs = calendarNowMs.value
  const kstNow = new Date(nowMs + CALENDAR_KST_OFFSET_MS)
  const todayUtcMs = Date.UTC(kstNow.getUTCFullYear(), kstNow.getUTCMonth(), kstNow.getUTCDate())
  const dow = kstNow.getUTCDay()
  const sundayUtcMs = Date.UTC(
    kstNow.getUTCFullYear(),
    kstNow.getUTCMonth(),
    kstNow.getUTCDate() - dow + calendarWeekOffset.value * 7
  )

  const weekDays = []
  for (let i = 0; i < 7; i++) {
    const dayUtcMs = sundayUtcMs + i * 86400000
    const d = new Date(dayUtcMs)
    const monthNum = d.getUTCMonth() + 1
    const dayNum = d.getUTCDate()
    weekDays.push({
      key: `${d.getUTCFullYear()}-${monthNum}-${dayNum}`,
      index: i,
      weekday: CALENDAR_WEEKDAYS_KO[i],
      year: d.getUTCFullYear(),
      monthNum,
      dayNum,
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

  const evType = calendarEventType.value
  const rawBars = []
  let todayClosingCount = 0
  let appliedInWeekCount = 0

  for (const guide of PARSED_CALENDAR_GUIDES) {
    const matchedApplied = findMatchingUnivsForGuide(guide.univ, appliedUnivSet.value)
    const isApplied = matchedApplied.length > 0
    const matchedForm = findMatchingUnivsForGuide(guide.univ, univList.value)
    const targetFormUniv = matchedApplied[0] || matchedForm[0] || ''
    const shortUniv = formatGuideUnivShort(guide.univ)

    for (let evIdx = 0; evIdx < guide.parsedEvents.length; evIdx++) {
      const ev = guide.parsedEvents[evIdx]
      if (ev.type !== evType) continue

      const evStartDayMs = toKstDayUtcMs(ev.startMs)
      const evEndDayMs = toKstDayUtcMs(ev.endMs)
      const startDiff = Math.round((evStartDayMs - sundayUtcMs) / 86400000)
      const endDiff = Math.round((evEndDayMs - sundayUtcMs) / 86400000)
      if (endDiff < 0 || startDiff > 6) continue

      const clampedStart = Math.max(0, startDiff)
      const clampedEnd = Math.min(6, endDiff)
      const startCol = clampedStart + 1
      const span = clampedEnd - clampedStart + 1
      const continuesLeft = startDiff < 0
      const continuesRight = endDiff > 6

      const daysToEnd = Math.round((evEndDayMs - todayUtcMs) / 86400000)
      const endClock = formatKstClock(ev.endMs)
      const endDateObj = new Date(evEndDayMs)
      const endShort = `${endDateObj.getUTCMonth() + 1}.${endDateObj.getUTCDate()}`

      let status = 'ongoing'
      let deadlineTag = ''
      if (nowMs > ev.endMs) {
        status = 'ended'
        deadlineTag = '마감'
      } else if (daysToEnd <= 0) {
        status = 'today'
        deadlineTag = endClock ? `오늘 ${endClock}` : '오늘 마감'
        todayClosingCount++
      } else if (daysToEnd === 1) {
        status = 'tomorrow'
        deadlineTag = endClock ? `내일 ${endClock}` : '내일 마감'
      } else if (nowMs < ev.startMs) {
        status = 'upcoming'
        deadlineTag = span >= 2 ? `~${endShort}` : ''
      } else {
        status = 'ongoing'
        deadlineTag = span >= 2 ? (endClock ? `~${endShort} ${endClock}` : `~${endShort}`) : ''
      }

      if (isApplied) appliedInWeekCount++

      const periodStr = evType === 'apply' ? guide.applyPeriod : guide.docPeriod
      const tooltipLines = [
        `${guide.univ} · ${ev.label}`,
        `일정: ${periodStr}`,
        `접수처: ${guide.portal}`
      ]
      if (isApplied) tooltipLines.push(`현재 ${selectedStudent.value} 학생 지원 대학`)
      if (targetFormUniv) tooltipLines.push('클릭 시 좌측 지원 대학 탐색으로 이동')

      rawBars.push({
        key: `${guide.id}-${evType}-${evIdx}`,
        guideUniv: guide.univ,
        colorTone: guide.colorTone,
        targetFormUniv,
        isApplied,
        startCol,
        span,
        continuesLeft,
        continuesRight,
        status,
        displayLabel: `${shortUniv} ${ev.label}`,
        deadlineTag,
        startMs: ev.startMs,
        endMs: ev.endMs,
        tierIndex: guide.tierIndex,
        tooltip: tooltipLines.join('\n')
      })
    }
  }

  rawBars.sort((a, b) => {
    const aEnded = a.status === 'ended' ? 1 : 0
    const bEnded = b.status === 'ended' ? 1 : 0
    if (aEnded !== bEnded) return aEnded - bEnded
    if (a.endMs !== b.endMs) return a.endMs - b.endMs
    if (a.startMs !== b.startMs) return a.startMs - b.startMs
    return a.tierIndex - b.tierIndex
  })

  const filteredBars = calendarScope.value === 'applied'
    ? rawBars.filter(b => b.isApplied)
    : rawBars

  return {
    weekDays,
    weekRangeText,
    bars: filteredBars,
    totalInWeekCount: rawBars.length,
    appliedInWeekCount,
    todayClosingCount
  }
})

function handleCalendarBarClick(bar) {
  if (!bar || !bar.targetFormUniv) return
  jumpToFormUniv(bar.targetFormUniv)
}

// 3-1. 기출문제 성적 상태
const studentPastExams = ref([])
const isLoadingPastExams = ref(false)
const showAddPastExamModal = ref(false)
const isSavingExam = ref(false)
const isPastExamFolded = ref(false)

const showPastExamExcelModal = ref(false)
const pastExamFileInput = ref(null)
const isUploadingPastExam = ref(false)

const newPastExam = ref({
  exam_year: 2024,
  subject_type: '영어', // '영어' | '수학' | '영+수'
  my_score: '',
  avg_score: '',
  eng_score: '',
  math_score: '',
  memo: ''
})

// 4. 모집요강 엑셀 업로드 모달 상태
const showQuotaModal = ref(false)
const quotaFileInput = ref(null)
const isUploadingQuota = ref(false)

// 5. 학생별 특이사항 비고 및 희망/스펙 상태
const studentNoteText = ref('')
const savedStudentNote = ref('')
const savedNoteUpdatedAt = ref('')
const isSavingNote = ref(false)
const isDeletingNote = ref(false)
const noteSaveMsg = ref('')
let noteSaveTimer = null

const studentProfile = ref({
  pref_major_1: '',
  pref_major_2: '',
  dislike_major: '',
  toeic_score: '',
  gpa_score: '',
  track: '학사'
})
const savedStudentProfileSnapshot = ref('')
function getProfileSnapshot(profile = studentProfile.value) {
  return JSON.stringify({
    pref_major_1: String(profile?.pref_major_1 || '').trim(),
    pref_major_2: String(profile?.pref_major_2 || '').trim(),
    dislike_major: String(profile?.dislike_major || '').trim(),
    toeic_score: String(profile?.toeic_score || '').trim(),
    gpa_score: String(profile?.gpa_score || '').trim()
  })
}
const isSavingProfile = ref(false)
const profileSaveMsg = ref('')
let profileSaveTimer = null

// 5-0. 학생 지원 구분(학사 ↔ 일반) 전환 모달 상태
const showTrackSwitchModal = ref(false)
const trackSwitchTarget = ref('학사')
const trackSwitchSyncApps = ref(true)
const trackSwitchIncludeSpecial = ref(false)
const isSwitchingTrack = ref(false)
const trackSwitchFeedback = ref('')
let trackSwitchFeedbackTimer = null

// 5-1. 원서 삭제 실행 취소(Undo) 스낵바 상태
const undoToast = ref({
  show: false,
  message: '',
  appData: null,
  timer: null
})

// 6. 유사 성적 선배 합격 대학 상태
const similarSeniorsList = ref([])
const similarSeniorsTarget = ref(null)
const isLoadingSimilar = ref(false)

// 7. 지원 대학:학과 리스트 인쇄 / PNG 저장 상태
const showPrintSlipModal = ref(false)
const printViewMode = ref('applied') // 'applied' (지원한 대학만) | 'all25' (25개 전체 양식)
const copySlipSuccess = ref('')
let copySlipTimer = null

const todayFormattedStr = computed(() => {
  const now = new Date()
  return `${now.getFullYear()}.${String(now.getMonth() + 1).padStart(2, '0')}.${String(now.getDate()).padStart(2, '0')}`
})

// 목표 대학 순서 정의 (서성한 중경외시 건동홍 국숭세단 광명상가 인가경 여대 한성 항공 순)
const TARGET_UNIV_ORDER_LIST = [
  // 1. 서성한
  { name: '서강대학교', match: u => u.includes('서강') },
  { name: '성균관대학교', match: u => u.includes('성균관') },
  { name: '한양대학교', match: u => u.includes('한양') },
  // 2. 중경외시
  { name: '중앙대학교', match: u => u.includes('중앙') },
  { name: '경희대학교', match: u => u.includes('경희') },
  { name: '한국외국어대학교', match: u => u.includes('한국외') || u.includes('외국어') },
  { name: '서울시립대학교', match: u => u.includes('시립') },
  // 3. 건동홍
  { name: '건국대학교', match: u => u.includes('건국') },
  { name: '동국대학교', match: u => u.includes('동국') },
  { name: '홍익대학교', match: u => u.includes('홍익') },
  // 4. 국숭세단
  { name: '국민대학교', match: u => u.includes('국민') },
  { name: '숭실대학교', match: u => u.includes('숭실') },
  { name: '세종대학교', match: u => u.includes('세종') },
  { name: '단국대학교', match: u => u.includes('단국') },
  // 5. 광명상가
  { name: '광운대학교', match: u => u.includes('광운') },
  { name: '명지대학교', match: u => u.includes('명지') },
  { name: '상명대학교', match: u => u.includes('상명') },
  { name: '가톨릭대학교', match: u => u.includes('가톨릭') },
  // 6. 인가경 · 아주
  { name: '인하대학교', match: u => u.includes('인하') },
  { name: '인천대학교', match: u => u.includes('인천') },
  { name: '가천대학교', match: u => u.includes('가천') },
  { name: '경기대학교', match: u => u.includes('경기') },
  { name: '아주대학교', match: u => u.includes('아주') },
  // 7. 여대 라인 (이대, 숙대, 동덕여대, 덕성여대, 서울여대)
  { name: '이화여자대학교', match: u => u.includes('이화') },
  { name: '숙명여자대학교', match: u => u.includes('숙명') },
  { name: '동덕여자대학교', match: u => u.includes('동덕') },
  { name: '덕성여자대학교', match: u => u.includes('덕성') },
  { name: '서울여자대학교', match: u => u.includes('서울여') || (u.includes('서울') && u.includes('여자')) },
  // 8. 한성, 항공, 공학대
  { name: '한성대학교', match: u => u.includes('한성') },
  { name: '한국항공대학교', match: u => u.includes('항공') },
  { name: '한국공학대학교', match: u => u.includes('한국공학') || u.includes('공학대') }
]

function getUnivMeta(univName) {
  if (!univName) return { name: '', rank: 999 }
  const clean = univName.replace(/\s+/g, '')
  for (let i = 0; i < TARGET_UNIV_ORDER_LIST.length; i++) {
    const item = TARGET_UNIV_ORDER_LIST[i]
    if (item.match(clean)) {
      return { name: item.name, rank: i }
    }
  }
  return { name: univName, rank: 900 }
}

// 🌟 상향, 하향 구분 없이 한 칸(전체 너비)으로 표시하는 대학 판별
// 서강, 성균, 한양, 중앙, 경희, 외대, 시립대, 이화여대, 홍익, 항공대, 공학대, 한성대
const UNIFIED_UNIV_KEYWORDS = [
  '서강', '성균', '한양', '중앙', '경희', '외대', '외국어', '시립', '이화', '홍익', '항공', '공학', '한성'
]

function isUnifiedUniv(univName) {
  if (!univName) return false
  const clean = univName.replace(/\s+/g, '')
  return UNIFIED_UNIV_KEYWORDS.some(k => clean.includes(k))
}

// 담긴 원서 목록 정렬 (서성한 중경외시 건동홍 국숭세단 광명상가 인가경 여대 한성 항공 순)
const sortedStudentApplications = computed(() => {
  return [...studentApplications.value].sort((a, b) => {
    const metaA = getUnivMeta(a.univ)
    const metaB = getUnivMeta(b.univ)
    if (metaA.rank !== metaB.rank) return metaA.rank - metaB.rank
    return (a.univ || '').localeCompare(b.univ || '', 'ko')
  })
})

// 🌟 구분형 대학 중 상향(▲) 지원 원서
const upwardApplications = computed(() => {
  return sortedStudentApplications.value.filter(a => !isUnifiedUniv(a.univ) && a.memo !== '하향')
})

// 🌟 구분형 대학 중 하향(▼) 지원 원서
const downwardApplications = computed(() => {
  return sortedStudentApplications.value.filter(a => !isUnifiedUniv(a.univ) && a.memo === '하향')
})

// 🌟 학과 이름 중 띄어쓰기가 있는 경우 첫 띄어쓰기 기준으로 줄바꿈
function formatMajorDisplay(major) {
  if (!major) return ''
  const firstSpaceIdx = major.indexOf(' ')
  if (firstSpaceIdx !== -1) {
    return major.slice(0, firstSpaceIdx) + '\n' + major.slice(firstSpaceIdx + 1).trim()
  }
  return major
}

const draggedAppId = ref(null)
const dragOverTarget = ref(null) // 'upward' | 'downward' | null

function onDragStart(event, app) {
  if (isUnifiedUniv(app.univ)) return
  draggedAppId.value = app.id
  if (event.dataTransfer) {
    event.dataTransfer.setData('text/plain', String(app.id))
    event.dataTransfer.effectAllowed = 'move'
  }
}

function onDragEnd() {
  draggedAppId.value = null
  dragOverTarget.value = null
}

function onDragOver(event, targetTier) {
  event.preventDefault()
  if (event.dataTransfer) {
    event.dataTransfer.dropEffect = 'move'
  }
  dragOverTarget.value = targetTier
}

function onDragLeave(event, targetTier) {
  if (dragOverTarget.value === targetTier) {
    dragOverTarget.value = null
  }
}

async function moveAppToTier(app, targetTier) {
  if (!app || isUnifiedUniv(app.univ)) return
  const newMemo = targetTier === 'downward' ? '하향' : '상향'
  if (app.memo === newMemo) return
  const prevMemo = app.memo
  app.memo = newMemo
  try {
    const res = await fetch(`${API_BASE}/api/applications/${app.id}/result`, {
      method: 'PATCH',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ memo: newMemo })
    })
    if (!res.ok) {
      app.memo = prevMemo
    }
  } catch (err) {
    app.memo = prevMemo
    console.error('지원 구분(상향/하향) 저장 실패:', err)
  }
}

async function onDrop(event, targetTier) {
  event.preventDefault()
  dragOverTarget.value = null
  const appIdStr = event.dataTransfer ? event.dataTransfer.getData('text/plain') : null
  const appId = appIdStr ? Number(appIdStr) : draggedAppId.value
  draggedAppId.value = null

  if (!appId) return
  const app = studentApplications.value.find(a => a.id === appId)
  if (!app || isUnifiedUniv(app.univ)) return
  await moveAppToTier(app, targetTier)
}

async function toggleAppTier(app) {
  if (isUnifiedUniv(app.univ)) return
  const newMemo = (app.memo === '하향') ? '상향' : '하향'
  const prevMemo = app.memo
  // 로컬 즉시 반영
  app.memo = newMemo
  try {
    const res = await fetch(`${API_BASE}/api/applications/${app.id}/result`, {
      method: 'PATCH',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ memo: newMemo })
    })
    if (!res.ok) {
      app.memo = prevMemo
    }
  } catch (err) {
    app.memo = prevMemo
    console.error('지원 구분(▲/▼) 저장 실패:', err)
  }
}

const closedApplicationsCount = computed(() => {
  return studentApplications.value.filter(a => a.is_closed).length
})

function computeAppTrackMismatch(app) {
  if (!app || app.is_closed || !app.is_quota_released) return false
  const type = (app.apply_type || studentProfile.value?.track || '학사').trim()
  if (type === '일반') {
    return !((app.gen_quota > 0) || (app.general_group_quota > 0))
  }
  if (type === '학사') {
    return !((app.bac_quota > 0) || (app.bachelor_group_quota > 0))
  }
  if (type === '농어촌') {
    return !((app.rural_quota > 0) || (app.rural_group_quota > 0))
  }
  if (type === '특성화') {
    return !((app.spe_quota > 0) || (app.specialized_group_quota > 0))
  }
  if (type === '재직자') {
    return !(app.worker_quota > 0)
  }
  if (type === '기회균형') return !(app.opp_quota > 0)
  return false
}

const appTrackMismatchSet = computed(() => {
  const s = new Set()
  for (const app of studentApplications.value) {
    if (app && app.id != null && computeAppTrackMismatch(app)) {
      s.add(app.id)
    }
  }
  return s
})

function isAppTrackMismatch(app) {
  if (!app) return false
  if (app.id != null) return appTrackMismatchSet.value.has(app.id)
  return computeAppTrackMismatch(app)
}

const trackMismatchApplicationsCount = computed(() => {
  return appTrackMismatchSet.value.size
})

const convertibleAppsCount = computed(() => {
  const curTrack = studentProfile.value?.track === '일반' ? '일반' : '학사'
  return studentApplications.value.filter(a => {
    const t = (a.apply_type || '').trim()
    return !t || t === curTrack
  }).length
})

const specialTrackAppsCount = computed(() => {
  return studentApplications.value.filter(a => {
    const t = (a.apply_type || '').trim()
    return t && t !== '일반' && t !== '학사'
  }).length
})

const incompatibleAppsPreview = computed(() => {
  const target = trackSwitchTarget.value
  const curTrack = studentProfile.value?.track === '일반' ? '일반' : '학사'
  return studentApplications.value.filter(a => {
    if (!a.is_quota_released || a.is_closed) return false
    const t = (a.apply_type || '').trim()
    const willBeTarget = trackSwitchIncludeSpecial.value || !t || t === curTrack || t === target
    if (!willBeTarget) return false
    if (target === '일반') {
      return !((a.gen_quota > 0) || (a.general_group_quota > 0))
    }
    if (target === '학사') {
      return !((a.bac_quota > 0) || (a.bachelor_group_quota > 0))
    }
    return false
  })
})

function openTrackSwitchModal(targetTrack) {
  if (!selectedStudent.value) return
  if (studentProfile.value.track === targetTrack) return
  trackSwitchTarget.value = targetTrack
  trackSwitchSyncApps.value = true
  trackSwitchIncludeSpecial.value = false
  showTrackSwitchModal.value = true
}

function closeTrackSwitchModal() {
  if (isSwitchingTrack.value) return
  showTrackSwitchModal.value = false
}

async function confirmTrackSwitch() {
  if (!selectedStudent.value || isSwitchingTrack.value) return
  const target = trackSwitchTarget.value
  isSwitchingTrack.value = true
  try {
    const res = await fetch(`${API_BASE}/api/student-track`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        student_name: selectedStudent.value,
        target_track: target,
        sync_applications: trackSwitchSyncApps.value,
        include_special_tracks: trackSwitchIncludeSpecial.value
      })
    })
    const data = await res.json().catch(() => ({}))
    if (!res.ok) {
      alert(data?.detail || '지원 구분 전환에 실패했습니다.')
      return
    }
    studentProfile.value.track = data.apply_track || target
    Object.keys(deptCache).forEach(k => delete deptCache[k])
    showTrackSwitchModal.value = false

    await Promise.all([
      fetchStudentApplications(),
      fetchStudentMonthlyScores(),
      selectedUniv.value ? fetchUnivDepartments(true) : Promise.resolve(),
      formUniv.value ? fetchFormMajors(true) : Promise.resolve()
    ])
    syncPlacementTrackFromStudent()

    const updatedCnt = Number(data.updated_apps_count || 0)
    const warnCnt = Array.isArray(data.incompatible_apps) ? data.incompatible_apps.length : 0
    trackSwitchFeedback.value = warnCnt > 0
      ? `${target} 전환 완료 (원서 ${updatedCnt}건 · 미선발 ${warnCnt}건 확인)`
      : `${target} 전환 완료 (원서 ${updatedCnt}건 동기화)`
    if (trackSwitchFeedbackTimer) clearTimeout(trackSwitchFeedbackTimer)
    trackSwitchFeedbackTimer = setTimeout(() => {
      trackSwitchFeedback.value = ''
    }, 4500)
  } catch (err) {
    console.error('지원 구분 전환 오류:', err)
    alert('지원 구분 전환 중 통신 오류가 발생했습니다.')
  } finally {
    isSwitchingTrack.value = false
  }
}

const changingAppTarget = ref(null)
const pickerPanelRef = ref(null)

const isMobileMajorsOpen = ref(false)

function toggleMobileMajors() {
  if (typeof window !== 'undefined' && window.innerWidth <= 768) {
    isMobileMajorsOpen.value = !isMobileMajorsOpen.value
  }
}

function startChangeMajor(app) {
  changingAppTarget.value = app
  isMobileMajorsOpen.value = true
  selectFormUniv(app.univ)
  nextTick(() => {
    if (typeof window !== 'undefined' && window.innerWidth <= 768 && pickerPanelRef.value) {
      pickerPanelRef.value.scrollIntoView({ behavior: 'smooth', block: 'start' })
    }
    if (majorSearchInput.value) {
      majorSearchInput.value.focus({ preventScroll: true })
    }
  })
}

function cancelChangeMajor() {
  changingAppTarget.value = null
}

const printDisplayList = computed(() => {
  if (printViewMode.value === 'applied') {
    return sortedStudentApplications.value.map((app, idx) => {
      const meta = getUnivMeta(app.univ)
      let majorLabel = app.major
      if (app.apply_type && app.apply_type !== '일반' && app.apply_type !== '학사') {
        majorLabel += ` [${app.apply_type}]`
      }
      return {
        id: app.id || idx,
        displayUniv: app.univ,
        displayMajor: app.is_closed ? `${majorLabel} (올해 미선발)` : majorLabel,
        isApplied: true,
        is_closed: app.is_closed,
        rank: meta.rank
      }
    })
  } else {
    const result = []
    const appliedList = [...studentApplications.value]
    const matchedAppIds = new Set()

    TARGET_UNIV_ORDER_LIST.forEach((spec, sIdx) => {
      const apps = appliedList.filter(a => spec.match((a.univ || '').replace(/\s+/g, '')))
      if (apps.length > 0) {
        apps.forEach(app => {
          matchedAppIds.add(app.id)
          let majorLabel = app.major
          if (app.apply_type && app.apply_type !== '일반' && app.apply_type !== '학사') {
            majorLabel += ` [${app.apply_type}]`
          }
          result.push({
            id: app.id,
            displayUniv: app.univ,
            displayMajor: app.is_closed ? `${majorLabel} (올해 미선발)` : majorLabel,
            isApplied: true,
            is_closed: app.is_closed,
            rank: sIdx
          })
        })
      } else {
        result.push({
          id: `empty-${spec.name}`,
          displayUniv: spec.name,
          displayMajor: '-',
          isApplied: false,
          is_closed: false,
          rank: sIdx
        })
      }
    })

    appliedList.filter(a => !matchedAppIds.has(a.id)).forEach((app, idx) => {
      let majorLabel = app.major
      if (app.apply_type && app.apply_type !== '일반' && app.apply_type !== '학사') {
        majorLabel += ` [${app.apply_type}]`
      }
      result.push({
        id: app.id || `extra-${idx}`,
        displayUniv: app.univ,
        displayMajor: app.is_closed ? `${majorLabel} (올해 미선발)` : majorLabel,
        isApplied: true,
        is_closed: app.is_closed,
        rank: 900 + idx
      })
    })

    return result
  }
})

const filteredUnivListTab1 = computed(() => {
  let list = univList.value
  if (univFilterMode.value === 'NEW') {
    list = list.filter(u => isNewQuotaUniv(u))
  }
  const kw = univSearchKeyword.value.trim().toLowerCase()
  if (!kw) return list
  return list.filter(u => u.toLowerCase().includes(kw))
})

// 미모집/개편 과거 학과 관련 상태 (모바일에선 초기 접힘, 데스크톱에선 초기 펼침)
const isClosedTab1Open = ref(false)
const isClosedTab2Open = ref(!(typeof window !== 'undefined' && window.innerWidth <= 768))

function alertClosedDepartment() {
  alert('해당 학과는 이번 모집요강에서 선발하지 않는 과거 학과이므로 원서에 담을 수 없습니다.')
}

const tab1HasTrackGroupUniv = computed(() => departmentRows.value.some(d => !!d.track_group))
const formHasTrackGroupUniv = computed(() => formMajorList.value.some(d => !!d.track_group))

// Tab 1: 현행 모집 학과만 상단 테이블에 표시 (계열(유형2) 통합 더미 행 제외)
const activeDepartments = computed(() => {
  const list = departmentRows.value.filter(d => {
    if (d.is_closed) return false
    if (d.college === '계열(유형2) 통합선발') return false
    if (deptFilter.value !== 'ALL' && d.dept !== deptFilter.value) return false
    return true
  })
  if (tab1HasTrackGroupUniv.value) {
    return [...list].sort((a, b) => (Number(a.id) || 0) - (Number(b.id) || 0))
  }
  return list
})

// Tab 1: 미모집/개편 과거 학과 (하단 접이식 테이블)
const closedDepartments = computed(() => {
  return departmentRows.value.filter(d => d.is_closed && (deptFilter.value === 'ALL' || d.dept === deptFilter.value))
})

const filteredDepartments = computed(() => {
  return activeDepartments.value
})

// Tab 1: 단과대학(계열) 존재 여부 및 그룹핑
const hasCollegesTab1 = computed(() => {
  return filteredDepartments.value.some(d => !!d.college)
})

const groupedTab1Departments = computed(() => {
  if (!hasCollegesTab1.value) {
    return [{
      collegeName: 'all',
      college: null,
      general_group_quota: 0,
      bachelor_group_quota: 0,
      trackGroupNotes: [],
      college_applicants: [],
      college_past_admissions: [],
      items: filteredDepartments.value
    }]
  }

  const hasTrackGroupUniv = tab1HasTrackGroupUniv.value
  const groups = []
  const groupMap = new Map()

  filteredDepartments.value.forEach(d => {
    const colName = d.college || '기타'
    if (!groupMap.has(colName)) {
      const g = {
        collegeName: colName,
        college: d.college || null,
        general_group_quota: hasTrackGroupUniv ? 0 : (d.general_group_quota || 0),
        bachelor_group_quota: hasTrackGroupUniv ? 0 : (d.bachelor_group_quota || 0),
        specialized_quota: hasTrackGroupUniv ? 0 : (d.spe || 0),
        rural_quota: hasTrackGroupUniv ? 0 : (d.rural || 0),
        trackGroupNotes: [],
        college_applicants: d.college_applicants || [],
        college_past_admissions: d.college_past_admissions || [],
        items: []
      }
      groupMap.set(colName, g)
      groups.push(g)
    } else {
      const g = groupMap.get(colName)
      if (!hasTrackGroupUniv) {
        if (!g.general_group_quota && d.general_group_quota) {
          g.general_group_quota = d.general_group_quota
        }
        if (!g.bachelor_group_quota && d.bachelor_group_quota) {
          g.bachelor_group_quota = d.bachelor_group_quota
        }
        if (!g.specialized_quota && d.spe) {
          g.specialized_quota = d.spe
        }
        if (!g.rural_quota && d.rural) {
          g.rural_quota = d.rural
        }
      }
      if ((!g.college_applicants || g.college_applicants.length === 0) && d.college_applicants && d.college_applicants.length > 0) {
        g.college_applicants = d.college_applicants
      }
      if ((!g.college_past_admissions || g.college_past_admissions.length === 0) && d.college_past_admissions && d.college_past_admissions.length > 0) {
        g.college_past_admissions = d.college_past_admissions
      }
    }
    groupMap.get(colName).items.push(d)
  })

  if (hasTrackGroupUniv) {
    groups.forEach(g => {
      const counts = new Map()
      g.items.forEach(item => {
        if (item.track_group) {
          counts.set(item.track_group, (counts.get(item.track_group) || 0) + 1)
        }
      })
      g.trackGroupNotes = Array.from(counts.entries()).map(([tg, cnt]) =>
        cnt === g.items.length ? `${tg} 통합 병행` : `${cnt}/${g.items.length}개 학과 ${tg}`
      )
    })
  }

  return groups
})

// Tab 1: 계열(유형2) 통합선발 인라인 섹션 (계열 행 바로 아래 소속 단과대/학과 배치)
const groupedTab1Sections = computed(() => {
  const hasTrackGroupUniv = tab1HasTrackGroupUniv.value
  const integratedRows = departmentRows.value
    .filter(d => !d.is_closed && d.college === '계열(유형2) 통합선발' && (deptFilter.value === 'ALL' || d.dept === deptFilter.value))
    .sort((a, b) => (Number(a.id) || 0) - (Number(b.id) || 0))

  const collegeTrackMap = new Map()
  if (hasTrackGroupUniv) {
    departmentRows.value.forEach(d => {
      if (!d.is_closed && d.college && d.college !== '계열(유형2) 통합선발' && d.track_group && !collegeTrackMap.has(d.college)) {
        collegeTrackMap.set(d.college, d.track_group)
      }
    })
  }

  return buildTrackGroupedSections(integratedRows, groupedTab1Departments.value, hasTrackGroupUniv, collegeTrackMap, 'collegeName')
})

const filteredStudentList = computed(() => {
  const kw = studentSearch.value.trim()
  if (!kw) return studentList.value
  return studentList.value.filter(s => s.includes(kw))
})

// Tab 2: 현행 모집 학과만 탐색 및 담기 목록에 표시 (계열(유형2) 통합 더미 행 제외)
const filteredFormMajors = computed(() => {
  const kw = majorKeyword.value.trim().toLowerCase()
  const hasTrackGroupUniv = formHasTrackGroupUniv.value
  const base = formMajorList.value.filter(d => {
    if (d.is_closed) return false
    if (d.college === '계열(유형2) 통합선발') return false
    const matchDept = formDeptFilter.value === 'ALL' || d.dept === formDeptFilter.value
    const kauSub = getKauIntegratedSubMajors(d.univ, d.major).toLowerCase()
    const matchKw = !kw || d.major.toLowerCase().includes(kw) || (d.track_group && d.track_group.toLowerCase().includes(kw)) || (kauSub && kauSub.includes(kw))
    return matchDept && matchKw
  })

  const shouldSort = stealthPlacementMode.value === 2 && placementSortMode.value !== 'default'

  if (shouldSort) {
    const asc = placementSortMode.value === 'asc'
    const track = placementApplyType.value
    return [...base].sort((a, b) => {
      const ra = getPlacementRank(a.univ, a.major, a.dept, track)?.rank_order
      const rb = getPlacementRank(b.univ, b.major, b.dept, track)?.rank_order
      const va = ra ?? 99999
      const vb = rb ?? 99999
      if (va !== vb) return asc ? (va - vb) : (vb - va)
      return 0
    })
  }
  if (hasTrackGroupUniv) {
    return [...base].sort((a, b) => (Number(a.id) || 0) - (Number(b.id) || 0))
  }
  return base
})

// Tab 2: 단과대학(계열) 존재 여부 및 그룹핑
const hasColleges = computed(() => {
  return filteredFormMajors.value.some(d => !!d.college)
})

const groupedFormMajors = computed(() => {
  if (!hasColleges.value) {
    return [{
      college: null,
      general_group_quota: 0,
      bachelor_group_quota: 0,
      trackGroupNotes: [],
      college_applicants: [],
      college_past_admissions: [],
      majors: filteredFormMajors.value
    }]
  }

  const hasTrackGroupUniv = formHasTrackGroupUniv.value
  const groups = []
  const groupMap = new Map()

  filteredFormMajors.value.forEach(d => {
    const colName = d.college || '기타'
    if (!groupMap.has(colName)) {
      const g = {
        college: colName,
        general_group_quota: hasTrackGroupUniv ? 0 : (d.general_group_quota || 0),
        bachelor_group_quota: hasTrackGroupUniv ? 0 : (d.bachelor_group_quota || 0),
        trackGroupNotes: [],
        college_applicants: d.college_applicants || [],
        college_past_admissions: d.college_past_admissions || [],
        majors: []
      }
      groupMap.set(colName, g)
      groups.push(g)
    } else {
      const g = groupMap.get(colName)
      if (!hasTrackGroupUniv) {
        if (!g.general_group_quota && d.general_group_quota) {
          g.general_group_quota = d.general_group_quota
        }
        if (!g.bachelor_group_quota && d.bachelor_group_quota) {
          g.bachelor_group_quota = d.bachelor_group_quota
        }
      }
      if ((!g.college_applicants || g.college_applicants.length === 0) && d.college_applicants && d.college_applicants.length > 0) {
        g.college_applicants = d.college_applicants
      }
      if ((!g.college_past_admissions || g.college_past_admissions.length === 0) && d.college_past_admissions && d.college_past_admissions.length > 0) {
        g.college_past_admissions = d.college_past_admissions
      }
    }
    groupMap.get(colName).majors.push(d)
  })

  if (hasTrackGroupUniv) {
    groups.forEach(g => {
      const counts = new Map()
      g.majors.forEach(item => {
        if (item.track_group) {
          counts.set(item.track_group, (counts.get(item.track_group) || 0) + 1)
        }
      })
      g.trackGroupNotes = Array.from(counts.entries()).map(([tg, cnt]) =>
        cnt === g.majors.length ? `${tg} 통합 병행` : `${cnt}/${g.majors.length}개 학과 ${tg}`
      )
    })
  }

  return groups
})

// Tab 2: 계열(유형2) 통합선발 인라인 섹션 (계열 행 바로 아래 소속 단과대/학과 배치)
const groupedFormSections = computed(() => {
  const kw = majorKeyword.value.trim().toLowerCase()
  const shouldSort = stealthPlacementMode.value === 2 && placementSortMode.value !== 'default'
  const hasTrackGroupUniv = !shouldSort && formHasTrackGroupUniv.value

  const integratedRows = formMajorList.value
    .filter(d => !d.is_closed && d.college === '계열(유형2) 통합선발' && (formDeptFilter.value === 'ALL' || d.dept === formDeptFilter.value))
    .sort((a, b) => (Number(a.id) || 0) - (Number(b.id) || 0))

  const collegeTrackMap = new Map()
  if (hasTrackGroupUniv) {
    formMajorList.value.forEach(d => {
      if (!d.is_closed && d.college && d.college !== '계열(유형2) 통합선발' && d.track_group && !collegeTrackMap.has(d.college)) {
        collegeTrackMap.set(d.college, d.track_group)
      }
    })
  }

  return buildTrackGroupedSections(integratedRows, groupedFormMajors.value, hasTrackGroupUniv, collegeTrackMap, 'college', kw)
})

// 현재 선택된 대학에 특성화/농어촌 정원이 하나라도 있는지 여부
const currentUnivHasExtraQuotas = computed(() => {
  return formMajorList.value.some(d =>
    !d.is_closed &&
    (formDeptFilter.value === 'ALL' || d.dept === formDeptFilter.value) &&
    (d.spe > 0 || d.rural > 0 || d.rural_group_quota > 0 || d.specialized_group_quota > 0)
  )
})

// 🎯 지원 전형 선택 모달 전용 옵션 리스트
const trackModalOptions = computed(() => {
  if (!trackSelectTarget.value) return []
  const d = trackSelectTarget.value
  const opts = []

  const genQuota = d.gen ?? d.gen_quota ?? 0
  const bacQuota = d.bac ?? d.bac_quota ?? 0
  const ruralQuota = d.rural ?? d.rural_quota ?? 0
  const speQuota = d.spe ?? d.spe_quota ?? 0
  const workerQuota = d.worker ?? d.worker_quota ?? 0
  const oppQuota = d.opp ?? d.opp_quota ?? 0
  const groupGenQuota = d.general_group_quota ?? (d.is_general_group ? (d.general_group_quota || 0) : 0)
  const groupBacQuota = d.bachelor_group_quota ?? (d.is_bachelor_group ? (d.bachelor_group_quota || 0) : 0)
  const ruralGroupQuota = d.rural_group_quota ?? 0
  const speGroupQuota = d.specialized_group_quota ?? 0

  if (genQuota > 0 && d.track_group && groupGenQuota > 0) {
    opts.push({
      type: '일반',
      label: '일반편입',
      quota: `개별 ${genQuota}명 + ${d.track_group} ${groupGenQuota}명`,
      badgeClass: 'type-gen',
      desc: `개별학과 + ${d.track_group}(유형2) 통합선발 병행`
    })
  } else if (genQuota > 0) {
    opts.push({
      type: '일반',
      label: '일반편입',
      quota: `${genQuota}명`,
      badgeClass: 'type-gen',
      desc: '일반편입학 전형'
    })
  } else if (groupGenQuota > 0 || d.is_general_group) {
    opts.push({
      type: '일반',
      label: d.track_group ? '일반편입 (계열통합)' : '일반편입 (광역선발)',
      quota: groupGenQuota > 0 ? `${groupGenQuota}명 (${d.track_group ? '계열통합' : '광역통합'})` : '광역통합',
      badgeClass: 'type-gen',
      desc: d.track_group
        ? `${d.track_group}(유형2) 일반 통합선발`
        : `${d.college || '계열'} 광역/통합 선발 (입학 후 전공 결정)`
    })
  }

  if (bacQuota > 0 && d.track_group && groupBacQuota > 0) {
    opts.push({
      type: '학사',
      label: '학사편입',
      quota: `개별 ${bacQuota}명 + ${d.track_group} ${groupBacQuota}명`,
      badgeClass: 'type-bac',
      desc: `개별학과 + ${d.track_group}(유형2) 학사 통합선발 병행`
    })
  } else if (bacQuota > 0) {
    opts.push({
      type: '학사',
      label: '학사편입',
      quota: `${bacQuota}명`,
      badgeClass: 'type-bac',
      desc: '학사학위 소지자 전형'
    })
  } else if (!isKyonggiCollegeBacSubMajor(d) && (groupBacQuota > 0 || d.is_bachelor_group)) {
    opts.push({
      type: '학사',
      label: d.track_group ? '학사편입 (계열통합)' : '학사편입 (단과대 통합)',
      quota: groupBacQuota > 0 ? `${groupBacQuota}명 (${d.track_group ? '계열통합' : '단과대 통합'})` : '단과대 통합',
      badgeClass: 'type-bac',
      desc: d.track_group
        ? `${d.track_group}(유형2) 학사 통합선발`
        : `${d.college || '단과대학'} 소속 학과 통합 성적순 선발`
    })
  }

  if (ruralQuota > 0 && d.track_group && ruralGroupQuota > 0) {
    opts.push({
      type: '농어촌',
      label: '농어촌학생',
      quota: `개별 ${ruralQuota}명 + 계열 ${ruralGroupQuota}명`,
      badgeClass: 'type-rural',
      desc: `정원외 농어촌학생 (${d.track_group} 통합 병행)`
    })
  } else if (ruralQuota > 0) {
    opts.push({
      type: '농어촌',
      label: '농어촌학생',
      quota: `${ruralQuota}명`,
      badgeClass: 'type-rural',
      desc: '정원외 농어촌학생 특별전형'
    })
  } else if (ruralGroupQuota > 0) {
    opts.push({
      type: '농어촌',
      label: '농어촌학생 (계열통합)',
      quota: `${ruralGroupQuota}명 (계열통합)`,
      badgeClass: 'type-rural',
      desc: `${d.track_group || '계열'} 정원외 농어촌학생 통합선발`
    })
  }

  if (speQuota > 0 && d.track_group && speGroupQuota > 0) {
    opts.push({
      type: '특성화',
      label: '특성화고교',
      quota: `개별 ${speQuota}명 + 계열 ${speGroupQuota}명`,
      badgeClass: 'type-spe',
      desc: `정원외 특성화고교 (${d.track_group} 통합 병행)`
    })
  } else if (speQuota > 0) {
    opts.push({
      type: '특성화',
      label: '특성화고교',
      quota: `${speQuota}명`,
      badgeClass: 'type-spe',
      desc: '정원외 특성화고교출신자 특별전형'
    })
  } else if (speGroupQuota > 0) {
    opts.push({
      type: '특성화',
      label: '특성화고교 (계열통합)',
      quota: `${speGroupQuota}명 (계열통합)`,
      badgeClass: 'type-spe',
      desc: `${d.track_group || '계열'} 정원외 특성화고교 통합선발`
    })
  }

  if (workerQuota > 0) {
    opts.push({
      type: '재직자',
      label: '재직자전형',
      quota: `${workerQuota}명`,
      badgeClass: 'type-worker',
      desc: '정원외 재직자 특별전형'
    })
  }

  if (oppQuota > 0) {
    opts.push({
      type: '기회균형',
      label: '기회균형',
      quota: `${oppQuota}명`,
      badgeClass: 'type-opp',
      desc: '정원외 기회균형 특별전형'
    })
  }

  if (opts.length === 0) {
    opts.push(
      { type: '일반', label: '일반편입', quota: '0명', badgeClass: 'type-gen', desc: '일반편입학' },
      { type: '학사', label: '학사편입', quota: '0명', badgeClass: 'type-bac', desc: '학사편입학' },
      { type: '농어촌', label: '농어촌학생', quota: '0명', badgeClass: 'type-rural', desc: '정원외 농어촌학생' },
      { type: '특성화', label: '특성화고교', quota: '0명', badgeClass: 'type-spe', desc: '정원외 특성화고교출신자' }
    )
  }
  return opts
})

// 현재 모달 대상 학과의 학생 기존 지원 전형
const currentAppliedTrackType = computed(() => {
  if (!trackSelectTarget.value) return null
  const existing = appliedAppMap.value.get(`${trackSelectTarget.value.univ}\0${trackSelectTarget.value.major}`)
  return existing ? (existing.apply_type || studentProfile.value?.track || '학사') : null
})

function openTrackSelectModal(deptItem) {
  trackSelectTarget.value = deptItem
  showTrackSelectModal.value = true
}

function openTrackSelectModalFromApp(app) {
  let target = formMajorList.value.find(d => d.univ === app.univ && d.major === app.major)
  if (!target && deptCache[app.univ]) {
    target = deptCache[app.univ].find(d => d.univ === app.univ && d.major === app.major)
  }
  if (!target && app.univ && app.univ.includes('경기') && !(app.bac_quota > 0) && (app.bachelor_group_quota > 0) && !(app.general_group_quota > 0)) {
    const cachedList = (formMajorList.value.length && formMajorList.value[0]?.univ === app.univ)
      ? formMajorList.value
      : (deptCache[app.univ] || [])
    const isCollegeUnit = cachedList.some(d => d.college === app.major) || String(app.major || '').endsWith('학부')
    if (isCollegeUnit) {
      target = {
        univ: app.univ,
        major: app.major,
        dept: app.dept || app.department || '',
        gen: 0,
        bac: app.bachelor_group_quota ?? 0,
        rural: 0,
        spe: 0,
        worker: 0,
        opp: 0,
        college: app.major,
        general_group_quota: 0,
        bachelor_group_quota: 0,
        is_college_bac_unit: true,
        is_closed: app.is_closed
      }
    }
  }
  if (!target) {
    target = {
      univ: app.univ,
      major: app.major,
      dept: app.dept || app.department || '',
      gen: app.gen_quota ?? 0,
      bac: app.bac_quota ?? 0,
      rural: app.rural_quota ?? 0,
      spe: app.spe_quota ?? 0,
      worker: app.worker_quota ?? 0,
      opp: app.opp_quota ?? 0,
      college: app.college,
      track_group: app.track_group,
      general_group_quota: app.general_group_quota ?? 0,
      is_general_group: app.is_general_group,
      bachelor_group_quota: app.bachelor_group_quota ?? 0,
      is_bachelor_group: app.is_bachelor_group,
      rural_group_quota: app.rural_group_quota ?? 0,
      specialized_group_quota: app.specialized_group_quota ?? 0,
      is_closed: app.is_closed
    }
  }
  openTrackSelectModal(target)
}

function closeTrackSelectModal() {
  showTrackSelectModal.value = false
  trackSelectTarget.value = null
}

async function selectTrackAndApply(type) {
  if (!trackSelectTarget.value) return
  const dept = trackSelectTarget.value
  await applyWithSpecificType(dept, type)
  closeTrackSelectModal()
}

async function removeTargetApplication() {
  if (!trackSelectTarget.value) return
  const dept = trackSelectTarget.value
  const existing = appliedAppMap.value.get(`${dept.univ}\0${dept.major}`)
  if (existing) {
    await handleRemoveApplication(existing.id)
  }
  closeTrackSelectModal()
}

// ⚡ + 버튼 호버 시 옆에 뜨는 간편 전형 선택 팝오버 상태 및 헬퍼
const hoveredMajorId = ref(null)
let popoverLeaveTimer = null

function onHoverPickBtn(d) {
  if (popoverLeaveTimer) clearTimeout(popoverLeaveTimer)
  hoveredMajorId.value = d.id
}

function onLeavePickBtn(d) {
  popoverLeaveTimer = setTimeout(() => {
    if (hoveredMajorId.value === d.id) {
      hoveredMajorId.value = null
    }
  }, 220)
}

function getAvailableTracks(d) {
  if (!d) return []
  const tracks = []
  if (d.gen > 0 && d.track_group && d.general_group_quota > 0) {
    tracks.push({ type: '일반', label: '일반', quotaText: `${d.gen}+계${d.general_group_quota}`, badgeClass: 'type-gen' })
  } else if (d.gen > 0) {
    tracks.push({ type: '일반', label: '일반', quotaText: `${d.gen}명`, badgeClass: 'type-gen' })
  } else if (d.is_general_group || (d.general_group_quota > 0)) {
    tracks.push({
      type: '일반',
      label: '일반',
      quotaText: d.general_group_quota > 0 ? (d.track_group ? `계${d.general_group_quota}명` : `통합 ${d.general_group_quota}명`) : '통합',
      badgeClass: 'type-gen'
    })
  }

  if (d.bac > 0 && d.track_group && d.bachelor_group_quota > 0) {
    tracks.push({ type: '학사', label: '학사', quotaText: `${d.bac}+계${d.bachelor_group_quota}`, badgeClass: 'type-bac' })
  } else if (d.bac > 0) {
    tracks.push({ type: '학사', label: '학사', quotaText: `${d.bac}명`, badgeClass: 'type-bac' })
  } else if (!isKyonggiCollegeBacSubMajor(d) && (d.is_bachelor_group || (d.bachelor_group_quota > 0))) {
    tracks.push({
      type: '학사',
      label: '학사',
      quotaText: d.bachelor_group_quota > 0 ? (d.track_group ? `계${d.bachelor_group_quota}명` : `통합 ${d.bachelor_group_quota}명`) : '통합',
      badgeClass: 'type-bac'
    })
  }

  if (d.rural > 0 && d.track_group && d.rural_group_quota > 0) {
    tracks.push({ type: '농어촌', label: '농어촌', quotaText: `${d.rural}+계${d.rural_group_quota}`, badgeClass: 'type-rural' })
  } else if (d.rural > 0) {
    tracks.push({ type: '농어촌', label: '농어촌', quotaText: `${d.rural}명`, badgeClass: 'type-rural' })
  } else if (d.rural_group_quota > 0) {
    tracks.push({ type: '농어촌', label: '농어촌', quotaText: `계${d.rural_group_quota}명`, badgeClass: 'type-rural' })
  }

  if (d.spe > 0 && d.track_group && d.specialized_group_quota > 0) {
    tracks.push({ type: '특성화', label: '특성화', quotaText: `${d.spe}+계${d.specialized_group_quota}`, badgeClass: 'type-spe' })
  } else if (d.spe > 0) {
    tracks.push({ type: '특성화', label: '특성화', quotaText: `${d.spe}명`, badgeClass: 'type-spe' })
  } else if (d.specialized_group_quota > 0) {
    tracks.push({ type: '특성화', label: '특성화', quotaText: `계${d.specialized_group_quota}명`, badgeClass: 'type-spe' })
  }

  if (d.worker > 0 || d.worker_quota > 0) {
    const wq = d.worker ?? d.worker_quota
    tracks.push({ type: '재직자', label: '재직자', quotaText: `${wq}명`, badgeClass: 'type-worker' })
  }

  if (d.opp > 0 || d.opp_quota > 0) {
    const oq = d.opp ?? d.opp_quota
    tracks.push({ type: '기회균형', label: '기회균형', quotaText: `${oq}명`, badgeClass: 'type-opp' })
  }

  if (tracks.length === 0) {
    tracks.push(
      { type: '일반', label: '일반', quotaText: '선발', badgeClass: 'type-gen' },
      { type: '학사', label: '학사', quotaText: '선발', badgeClass: 'type-bac' }
    )
  }
  return tracks
}

async function handleRemoveApplicationByDept(d) {
  if (!selectedStudent.value || isSavingApp.value) return
  const existing = appliedAppMap.value.get(`${d.univ}\0${d.major}`)
  if (existing) {
    await handleRemoveApplication(existing.id)
  }
  hoveredMajorId.value = null
}

function handlePickBtnClick(d) {
  if (d.is_closed) return
  const tracks = getAvailableTracks(d)
  if (tracks.length === 1) {
    toggleApplication(d)
    hoveredMajorId.value = null
  } else {
    hoveredMajorId.value = hoveredMajorId.value === d.id ? null : d.id
  }
}

function handleMajorRowClick(deptItem) {
  if (deptItem.is_closed) {
    alert('해당 학과는 이번 모집요강에서 선발하지 않는 과거 학과이므로 원서에 담을 수 없습니다.')
    return
  }
  if (changingAppTarget.value) {
    toggleApplication(deptItem)
    return
  }
  const tracks = getAvailableTracks(deptItem)
  if (tracks.length === 1) {
    toggleApplication(deptItem)
  } else {
    hoveredMajorId.value = hoveredMajorId.value === deptItem.id ? null : deptItem.id
  }
}

// Tab 2: 전체 대학 대상 검색 결과
const filteredGlobalMajors = computed(() => {
  return globalSearchResults.value.filter(d => {
    if (globalDeptFilter.value === 'ALL') return true
    return d.dept === globalDeptFilter.value
  })
})

function setGlobalDeptFilter(dept) {
  globalDeptFilter.value = dept
  if (globalKeyword.value.trim()) {
    triggerGlobalSearch()
  }
}

function onGlobalKeywordInput() {
  if (globalSearchTimer) clearTimeout(globalSearchTimer)
  globalSearchTimer = setTimeout(() => {
    triggerGlobalSearch()
  }, 250)
}

async function triggerGlobalSearch() {
  const kw = globalKeyword.value.trim()
  if (!kw) {
    globalSearchReqSeq++
    globalSearchResults.value = []
    isSearchingGlobal.value = false
    return
  }
  const reqSeq = ++globalSearchReqSeq
  isSearchingGlobal.value = true
  try {
    const res = await fetch(`${API_BASE}/api/quota/search-majors?keyword=${encodeURIComponent(kw)}&dept=${globalDeptFilter.value}`)
    if (res.ok) {
      const data = await res.json()
      if (reqSeq === globalSearchReqSeq && globalKeyword.value.trim() === kw) {
        globalSearchResults.value = data
      }
    }
  } catch (err) {
    console.error('전체 대학 학과 검색 실패:', err)
  } finally {
    if (reqSeq === globalSearchReqSeq) {
      isSearchingGlobal.value = false
    }
  }
}

// Tab 2: 미모집/개편 과거 학과 (과거 합격생 조회용 하단 접이식 목록)
const closedFormMajors = computed(() => {
  const kw = majorKeyword.value.trim().toLowerCase()
  return formMajorList.value.filter(d => {
    if (!d.is_closed) return false
    const matchDept = formDeptFilter.value === 'ALL' || d.dept === formDeptFilter.value
    const matchKw = !kw || d.major.toLowerCase().includes(kw)
    return matchDept && matchKw
  })
})

const getPastTooltip = (pastList) => {
  if (!pastList || pastList.length === 0) return '과거 합격생 데이터 없음'
  return pastList
    .map(p => {
      const yearStr = p.year ? `${String(p.year).slice(-2)}'` : ''
      const typeStr = p.type ? `[${p.type}]` : ''
      const nameStr = p.student_name || '합격생'
      const engStr = p.eng && p.eng !== '-' ? `영 ${p.eng}` : ''
      const mathStr = p.math && p.math !== '-' && Number(p.math) > 0 ? `수 ${p.math}` : ''
      const scoreStr = [engStr, mathStr].filter(Boolean).join(' / ') || '-'
      return `${yearStr} ${typeStr} ${nameStr}: ${scoreStr}`.trim()
    })
    .join('\n')
}

const appliedUnivSet = computed(() => new Set(studentApplications.value.map(a => a.univ)))

const appliedAppMap = computed(() => {
  const map = new Map()
  for (const a of studentApplications.value) {
    map.set(`${a.univ}\0${a.major}`, a)
  }
  return map
})

const sortedUnivList = computed(() => {
  return [...univList.value].sort((a, b) => a.localeCompare(b, 'ko'))
})

const appliedUnivList = computed(() => {
  return Array.from(appliedUnivSet.value)
})

const currentUnivPastExams = computed(() => {
  if (!formUniv.value) return []
  // 단국대학교(천안)은 기출문제가 없으므로 기출 점수를 노출하지 않음 (죽전만 노출)
  if (formUniv.value.includes('단국') && formUniv.value.includes('천안')) {
    return []
  }
  const uClean = formUniv.value.replace(/대학교|대학/g, '').split('(')[0].trim()
  return studentPastExams.value.filter(s => {
    if (s.univ && s.univ.includes('천안')) return false
    const sUniv = (s.univ || '').replace(/대학교|대학/g, '').split('(')[0].trim()
    return s.univ === formUniv.value || sUniv === uClean || formUniv.value.includes(sUniv) || s.univ.includes(uClean)
  }).sort((a, b) => b.exam_year - a.exam_year)
})

const currentUnivPastExamStats = computed(() => {
  const list = currentUnivPastExams.value
  if (!list.length) return null
  const total = list.reduce((acc, cur) => acc + (Number(cur.my_score) || 0), 0)
  const avg = (total / list.length).toFixed(1)
  const latest = list[0]
  return {
    count: list.length,
    avgMyScore: avg.endsWith('.0') ? parseInt(avg) : avg,
    latestYear: latest.exam_year,
    latestScore: latest.my_score
  }
})

function isMajorApplied(univ, major) {
  return appliedAppMap.value.has(`${univ}\0${major}`)
}

function getGenCount(dept) {
  return getDeptStats(dept).gen
}

function getBacCount(dept) {
  return getDeptStats(dept).bac
}

function getSpeCount(dept) {
  return getDeptStats(dept).spe
}

function getRuralCount(dept) {
  return getDeptStats(dept).rural
}

function getDeptPillClass(dept) {
  if (!dept) return 'etc'
  if (dept.includes('자연')) return 'nat'
  if (dept.includes('인문')) return 'hum'
  if (dept.includes('예체능')) return 'art'
  return 'etc'
}

function getTagTypeClass(type) {
  if (type === '특성화') return 'tag-spe'
  if (type === '재직자') return 'tag-worker'
  if (type === '농어촌') return 'tag-rural'
  if (type === '기회균형') return 'tag-opp'
  if (type === '학사') return 'tag-bac'
  return 'tag-gen'
}

function getTypeBadgeClass(type) {
  if (type === '특성화') return 'type-spe'
  if (type === '재직자') return 'type-worker'
  if (type === '농어촌') return 'type-rural'
  if (type === '기회균형') return 'type-opp'
  if (type === '학사') return 'type-bac'
  return 'type-gen'
}

function getAppliedMajorType(univ, major) {
  const found = appliedAppMap.value.get(`${univ}\0${major}`)
  return found ? (found.apply_type || studentProfile.value?.track || '학사') : null
}

// 공통 대학 데이터 로더 (캐시 + 동시 요청 중복 제거 -> 즉시 전환)
async function getDepartmentsCached(univ, forceRefresh = false) {
  if (!forceRefresh && deptCache[univ]) {
    return deptCache[univ]
  }
  if (!forceRefresh && deptPromiseCache[univ]) {
    return deptPromiseCache[univ]
  }
  const promise = fetch(`${API_BASE}/api/quota/departments?univ=${encodeURIComponent(univ)}`)
    .then(res => {
      if (!res.ok) throw new Error(`HTTP ${res.status}`)
      return res.json()
    })
    .then(data => {
      deptCache[univ] = data
      delete deptPromiseCache[univ]
      return data
    })
    .catch(err => {
      delete deptPromiseCache[univ]
      throw err
    })
  deptPromiseCache[univ] = promise
  return promise
}

// 학점은행제 지원자격 조회
async function loadEligibility(univ) {
  isEditingEligibility.value = false
  if (eligCache[univ] !== undefined) {
    eligibilityText.value = eligCache[univ]
    return
  }
  try {
    const res = await fetch(`${API_BASE}/api/quota/eligibility?univ=${encodeURIComponent(univ)}`)
    if (res.ok) {
      const data = await res.json()
      eligCache[univ] = data.eligibility_text || ''
      eligibilityText.value = eligCache[univ]
    }
  } catch (err) {
    eligibilityText.value = ''
  }
}

function startEditEligibility() {
  eligibilityDraft.value = eligibilityText.value
  isEditingEligibility.value = true
}

function cancelEditEligibility() {
  isEditingEligibility.value = false
}

async function saveEligibility() {
  isSavingElig.value = true
  try {
    const res = await fetch(`${API_BASE}/api/quota/eligibility`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        univ: selectedUniv.value,
        eligibility_text: eligibilityDraft.value.trim()
      })
    })
    if (res.ok) {
      eligibilityText.value = eligibilityDraft.value.trim()
      eligCache[selectedUniv.value] = eligibilityText.value
      isEditingEligibility.value = false
    }
  } catch (err) {
    alert('지원자격 저장 중 오류가 발생했습니다.')
  } finally {
    isSavingElig.value = false
  }
}

async function selectTab1Univ(univ) {
  selectedUniv.value = univ
  await Promise.all([
    fetchUnivDepartments(),
    loadEligibility(univ)
  ])
}

async function fetchStudentMonthlyScores(targetStudent = selectedStudent.value, reqSeq = studentReqSeq) {
  if (!targetStudent) {
    studentScoreData.value = null
    return
  }
  try {
    const res = await fetch(`${API_BASE}/api/student-monthly-scores?student_name=${encodeURIComponent(targetStudent)}`)
    if (!res.ok) {
      if (reqSeq === studentReqSeq && selectedStudent.value === targetStudent) {
        studentScoreData.value = null
      }
      return
    }
    const data = await res.json()
    if (reqSeq !== studentReqSeq || selectedStudent.value !== targetStudent) return
    if (data && data.status === 'success') {
      studentScoreData.value = data
    } else {
      studentScoreData.value = null
    }
  } catch (err) {
    console.error('학생 월별 성적 조회 실패:', err)
    if (reqSeq === studentReqSeq && selectedStudent.value === targetStudent) {
      studentScoreData.value = null
    }
  }
}

async function fetchStudentNote(targetStudent = selectedStudent.value, reqSeq = studentReqSeq) {
  if (!targetStudent) {
    studentNoteText.value = ''
    savedStudentNote.value = ''
    savedNoteUpdatedAt.value = ''
    studentProfile.value = {
      pref_major_1: '',
      pref_major_2: '',
      dislike_major: '',
      toeic_score: '',
      gpa_score: '',
      track: '학사'
    }
    savedStudentProfileSnapshot.value = getProfileSnapshot()
    return
  }
  try {
    const res = await fetch(`${API_BASE}/api/student-notes?student_name=${encodeURIComponent(targetStudent)}`)
    if (!res.ok) return
    const data = await res.json()
    if (reqSeq !== studentReqSeq || selectedStudent.value !== targetStudent) return
    // 💡 기존 저장된 메모를 입력창에 기본으로 불러와 바로 수정 가능하도록 설정
    studentNoteText.value = data.memo || ''
    savedStudentNote.value = data.memo || ''
    savedNoteUpdatedAt.value = data.updated_at || ''
    studentProfile.value = {
      pref_major_1: data.pref_major_1 || '',
      pref_major_2: data.pref_major_2 || '',
      dislike_major: data.dislike_major || '',
      toeic_score: data.toeic_score || '',
      gpa_score: data.gpa_score || '',
      track: data.apply_track === '일반' ? '일반' : '학사'
    }
    savedStudentProfileSnapshot.value = getProfileSnapshot()
  } catch (err) {
    console.error('학생 비고 및 정보 조회 실패:', err)
  }
}

async function saveStudentNote(isAuto = false) {
  if (!selectedStudent.value || isSavingNote.value) return
  const textToSave = studentNoteText.value.trim()
  
  if (!textToSave && !savedStudentNote.value) return // 내용도 없고 저장된 것도 없으면 저장 건너뜀
  if (!textToSave && savedStudentNote.value) {
    if (!isAuto) {
      if (!confirm('메모 내용이 비어있습니다. 기존 저장된 메모를 삭제하시겠습니까?')) return
    } else {
      return // 자동 저장 시에는 빈 내용으로 기존 메모를 덮어쓰지 않음
    }
  }

  isSavingNote.value = true
  noteSaveMsg.value = ''
  try {
    const res = await fetch(`${API_BASE}/api/student-notes`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        student_name: selectedStudent.value,
        memo: textToSave,
        pref_major_1: studentProfile.value.pref_major_1,
        pref_major_2: studentProfile.value.pref_major_2,
        dislike_major: studentProfile.value.dislike_major,
        toeic_score: studentProfile.value.toeic_score,
        gpa_score: studentProfile.value.gpa_score
      })
    })
    if (res.ok) {
      savedStudentNote.value = textToSave
      studentNoteText.value = textToSave
      savedStudentProfileSnapshot.value = getProfileSnapshot()
      const now = new Date()
      savedNoteUpdatedAt.value = `${now.getFullYear()}-${String(now.getMonth() + 1).padStart(2, '0')}-${String(now.getDate()).padStart(2, '0')} ${String(now.getHours()).padStart(2, '0')}:${String(now.getMinutes()).padStart(2, '0')}:${String(now.getSeconds()).padStart(2, '0')}`
      noteSaveMsg.value = isAuto ? '자동 저장됨 ✓' : '저장됨 ✓'
      if (noteSaveTimer) clearTimeout(noteSaveTimer)
      noteSaveTimer = setTimeout(() => {
        noteSaveMsg.value = ''
      }, 2500)
    }
  } catch (err) {
    console.error('학생 비고 저장 실패:', err)
  } finally {
    isSavingNote.value = false
  }
}

async function autoSaveStudentNote() {
  if (!selectedStudent.value || isSavingNote.value) return
  const textToSave = studentNoteText.value.trim()
  // 기존 저장된 내용과 동일하면 불필요한 API 요청 방지
  if (textToSave === (savedStudentNote.value || '').trim()) return
  if (!textToSave) return
  await saveStudentNote(true)
}

async function deleteSavedNote() {
  if (!selectedStudent.value || isDeletingNote.value) return
  if (!confirm(`'${selectedStudent.value}' 학생의 저장된 메모를 삭제하시겠습니까?`)) return

  isDeletingNote.value = true
  try {
    const res = await fetch(`${API_BASE}/api/student-notes`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        student_name: selectedStudent.value,
        memo: '', // 빈 문자열로 메모 삭제
        pref_major_1: studentProfile.value.pref_major_1,
        pref_major_2: studentProfile.value.pref_major_2,
        dislike_major: studentProfile.value.dislike_major,
        toeic_score: studentProfile.value.toeic_score,
        gpa_score: studentProfile.value.gpa_score
      })
    })
    if (res.ok) {
      savedStudentNote.value = ''
      savedNoteUpdatedAt.value = ''
      studentNoteText.value = ''
    }
  } catch (err) {
    console.error('메모 삭제 실패:', err)
    alert('메모 삭제 중 오류가 발생했습니다.')
  } finally {
    isDeletingNote.value = false
  }
}

async function saveStudentProfile() {
  if (!selectedStudent.value || isSavingProfile.value) return
  isSavingProfile.value = true
  profileSaveMsg.value = ''
  try {
    const res = await fetch(`${API_BASE}/api/student-notes`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        student_name: selectedStudent.value,
        memo: savedStudentNote.value || '', // 💡 저장된 기존 메모 유지
        pref_major_1: studentProfile.value.pref_major_1,
        pref_major_2: studentProfile.value.pref_major_2,
        dislike_major: studentProfile.value.dislike_major,
        toeic_score: studentProfile.value.toeic_score,
        gpa_score: studentProfile.value.gpa_score
      })
    })
    if (res.ok) {
      savedStudentProfileSnapshot.value = getProfileSnapshot()
      profileSaveMsg.value = '저장됨 ✓'
      if (profileSaveTimer) clearTimeout(profileSaveTimer)
      profileSaveTimer = setTimeout(() => {
        profileSaveMsg.value = ''
      }, 2500)
    }
  } catch (err) {
    console.error('학생 희망/스펙 정보 저장 실패:', err)
  } finally {
    isSavingProfile.value = false
  }
}

function autoSaveStudentProfile() {
  if (!selectedStudent.value || isSavingProfile.value) return
  if (getProfileSnapshot() === savedStudentProfileSnapshot.value) return
  saveStudentProfile()
}

async function fetchSimilarSeniors(targetStudent = selectedStudent.value, reqSeq = studentReqSeq) {
  if (!targetStudent) {
    similarSeniorsList.value = []
    similarSeniorsTarget.value = null
    return
  }
  isLoadingSimilar.value = true
  try {
    const res = await fetch(`${API_BASE}/api/similar-senior-destinations?student_name=${encodeURIComponent(targetStudent)}`)
    if (!res.ok) {
      if (reqSeq === studentReqSeq && selectedStudent.value === targetStudent) {
        similarSeniorsList.value = []
        similarSeniorsTarget.value = null
      }
      return
    }
    const data = await res.json()
    if (reqSeq !== studentReqSeq || selectedStudent.value !== targetStudent) return
    if (data && data.status === 'success') {
      similarSeniorsList.value = data.similar_seniors || []
      similarSeniorsTarget.value = data.target || null
    } else {
      similarSeniorsList.value = []
      similarSeniorsTarget.value = null
    }
  } catch (err) {
    console.error('유사 지난 합격생 조회 실패:', err)
    if (reqSeq === studentReqSeq && selectedStudent.value === targetStudent) {
      similarSeniorsList.value = []
      similarSeniorsTarget.value = null
    }
  } finally {
    if (reqSeq === studentReqSeq && selectedStudent.value === targetStudent) {
      isLoadingSimilar.value = false
    }
  }
}

async function quickApplySimilar(univ, major) {
  if (isSavingApp.value || !selectedStudent.value) return

  const existing = appliedAppMap.value.get(`${univ}\0${major}`)

  if (existing) {
    await handleRemoveApplication(existing.id)
    return
  }

  isSavingApp.value = true
  const activeTrack = studentProfile.value?.track === '일반' ? '일반' : '학사'
  try {
    const res = await fetch(`${API_BASE}/api/applications`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        student_name: selectedStudent.value,
        univ: univ,
        major: major,
        apply_type: activeTrack
      })
    })

    if (res.ok) {
      delete deptCache[univ]
      await fetchStudentApplications()
      if (selectedUniv.value === univ) {
        await fetchUnivDepartments(true)
      }
      if (formUniv.value === univ) {
        await fetchFormMajors(true)
      }
    }
  } catch (err) {
    console.error('원서 담기 실패:', err)
  } finally {
    isSavingApp.value = false
  }
}

async function fetchAllowedStudents() {
  try {
    const res = await fetch(`${API_BASE}/all-students-2026`)
    if (!res.ok) return
    const data = await res.json()
    if (Array.isArray(data) && data.length > 0) {
      studentList.value = data
      const preferred = props.initialStudent && data.includes(props.initialStudent)
        ? props.initialStudent
        : data[0]
      const reqSeq = ++studentReqSeq
      selectedStudent.value = preferred
      await Promise.all([
        fetchStudentApplications(preferred, reqSeq),
        fetchStudentMonthlyScores(preferred, reqSeq),
        fetchStudentNote(preferred, reqSeq),
        fetchSimilarSeniors(preferred, reqSeq),
        fetchStudentPastExams({ targetStudent: preferred })
      ])
      if (reqSeq === studentReqSeq && selectedStudent.value === preferred) {
        syncPlacementTrackFromStudent()
      }
    }
  } catch (err) {
    console.error('학생 명단 로드 실패:', err)
  }
}

watch(
  () => [props.initialTab, props.initialStudent],
  ([newTab, newStudent]) => {
    if (newTab === 'student' || newTab === 'univ') {
      currentTab.value = newTab
    }
    if (newStudent && studentList.value.includes(newStudent) && selectedStudent.value !== newStudent) {
      selectStudent(newStudent)
    }
  }
)

async function selectStudent(name) {
  if (!name) return
  const prevStudent = selectedStudent.value
  const prevDraft = (studentNoteText.value || '').trim()
  const prevSaved = (savedStudentNote.value || '').trim()
  const prevProfile = { ...studentProfile.value }
  const prevProfileDirty = getProfileSnapshot(prevProfile) !== savedStudentProfileSnapshot.value
  // 💡 이전 학생의 작성 중이던 미저장 메모/희망정보가 있다면 학생 전환 전 자동 보관하여 유실 방지
  if (prevStudent && prevStudent !== name && ((prevDraft && prevDraft !== prevSaved) || prevProfileDirty)) {
    try {
      await fetch(`${API_BASE}/api/student-notes`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          student_name: prevStudent,
          memo: prevDraft || prevSaved,
          pref_major_1: prevProfile.pref_major_1,
          pref_major_2: prevProfile.pref_major_2,
          dislike_major: prevProfile.dislike_major,
          toeic_score: prevProfile.toeic_score,
          gpa_score: prevProfile.gpa_score
        })
      })
    } catch (err) {
      console.warn('학생 전환 전 이전 메모 자동 저장 실패:', err)
    }
  }
  const reqSeq = ++studentReqSeq
  changingAppTarget.value = null
  selectedStudent.value = name
  await Promise.all([
    fetchStudentApplications(name, reqSeq),
    fetchStudentMonthlyScores(name, reqSeq),
    fetchStudentNote(name, reqSeq),
    fetchSimilarSeniors(name, reqSeq),
    fetchStudentPastExams({ targetStudent: name })
  ])
  if (reqSeq === studentReqSeq && selectedStudent.value === name) {
    syncPlacementTrackFromStudent()
  }
}

function onSelectStudentChange() {
  selectStudent(selectedStudent.value)
}

function selectFirstMatchingStudent() {
  if (filteredStudentList.value.length > 0) {
    selectStudent(filteredStudentList.value[0])
    studentSearch.value = ''
  }
}

async function fetchUnivStatus() {
  try {
    const res = await fetch(`${API_BASE}/api/quota/univ-status`)
    if (!res.ok) return
    const data = await res.json()
    if (data && data.new_univ_list) {
      newUnivList.value = data.new_univ_list
      newUnivSet.value = new Set(data.new_univ_list)
    }
  } catch (err) {
    console.error('대학 모집요강 상태 조회 실패:', err)
  }
}

async function fetchUnivList() {
  try {
    const [resList] = await Promise.all([
      fetch(`${API_BASE}/api/quota/univ-list`),
      fetchUnivStatus()
    ])
    if (!resList.ok) return
    const data = await resList.json()
    if (data && data.length > 0) {
      univList.value = data
      if (!data.includes(selectedUniv.value)) {
        selectedUniv.value = data[0]
      }
      if (!data.includes(formUniv.value)) {
        formUniv.value = data[0]
      }
      await Promise.all([
        fetchUnivDepartments(),
        loadEligibility(selectedUniv.value),
        fetchFormMajors()
      ])
    }
  } catch (err) {
    console.error('대학 목록 조회 실패:', err)
  }
}

async function fetchUnivDepartments(force = false) {
  if (!deptCache[selectedUniv.value] || force) {
    isLoadingDepts.value = true
  }
  try {
    departmentRows.value = await getDepartmentsCached(selectedUniv.value, force)
  } catch (err) {
    console.error('학과 정원 조회 실패:', err)
  } finally {
    isLoadingDepts.value = false
  }
}

async function selectFormUniv(univ) {
  formUniv.value = univ
  majorKeyword.value = ''
  await fetchFormMajors()
  nextTick(() => {
    if (majorSearchInput.value) majorSearchInput.value.focus()
  })
}

async function jumpToFormUniv(univ) {
  if (formUniv.value !== univ) {
    await selectFormUniv(univ)
  }
  if (typeof window !== 'undefined' && window.innerWidth <= 768 && pickerPanelRef.value) {
    nextTick(() => {
      pickerPanelRef.value?.scrollIntoView({ behavior: 'smooth', block: 'start' })
    })
  }
}

async function fetchFormMajors(force = false) {
  try {
    formMajorList.value = await getDepartmentsCached(formUniv.value, force)
  } catch (err) {
    console.error('폼 학과 조회 실패:', err)
  }
}

async function fetchStudentApplications(targetStudent = selectedStudent.value, reqSeq = studentReqSeq) {
  if (!targetStudent) {
    studentApplications.value = []
    return
  }
  try {
    const res = await fetch(`${API_BASE}/api/applications?student_name=${encodeURIComponent(targetStudent)}`)
    if (!res.ok) return
    const data = await res.json()
    if (reqSeq === studentReqSeq && selectedStudent.value === targetStudent) {
      studentApplications.value = data
    }
  } catch (err) {
    console.error('학생 원서 목록 조회 실패:', err)
  }
}

function resolveDefaultApplyType(deptItem) {
  const studentTrack = studentProfile.value?.track === '일반' ? '일반' : '학사'
  const hasGen = (deptItem?.gen > 0) || (deptItem?.general_group_quota > 0)
  const hasBac = (deptItem?.bac > 0) || (!isKyonggiCollegeBacSubMajor(deptItem) && (deptItem?.bachelor_group_quota > 0))
  if (studentTrack === '일반') {
    if (hasGen) return '일반'
    if (hasBac) return '학사'
    const tracks = getAvailableTracks(deptItem)
    return tracks[0]?.type || '일반'
  }
  if (hasBac) return '학사'
  if (hasGen) return '일반'
  const tracks = getAvailableTracks(deptItem)
  return tracks[0]?.type || '학사'
}

async function toggleApplication(deptItem) {
  if (deptItem.is_closed) {
    alert('해당 학과는 이번 모집요강에서 선발하지 않는 과거 학과이므로 원서에 담을 수 없습니다.')
    return
  }
  if (isSavingApp.value || !selectedStudent.value) return

  // 🔄 학과 변경 모드 진행 중인 경우: 기존 원서 제거 후 새 학과로 자동 교체
  if (changingAppTarget.value) {
    const oldApp = changingAppTarget.value
    if (oldApp.univ !== deptItem.univ) {
      if (!confirm(`현재 [${oldApp.univ} - ${oldApp.major}] 학과 변경 중입니다.\n[${deptItem.univ} - ${deptItem.major}] 학과로 대체 변경하시겠습니까?`)) {
        return
      }
    }
    isSavingApp.value = true
    const replaceTrack = resolveDefaultApplyType(deptItem)
    try {
      const delRes = await fetch(`${API_BASE}/api/applications/${oldApp.id}`, { method: 'DELETE' })
      if (!delRes.ok) {
        throw new Error('기존 원서 삭제 실패')
      }
      delete deptCache[oldApp.univ]
      const res = await fetch(`${API_BASE}/api/applications`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          student_name: selectedStudent.value,
          univ: deptItem.univ,
          major: deptItem.major,
          apply_type: replaceTrack
        })
      })
      if (res.ok) {
        delete deptCache[deptItem.univ]
        changingAppTarget.value = null
        await fetchStudentApplications()
        if (selectedUniv.value === deptItem.univ) await fetchUnivDepartments(true)
        if (formUniv.value === deptItem.univ) await fetchFormMajors(true)
        alert(`[${deptItem.univ}] 지원 학과가 '${oldApp.major}'에서 '${deptItem.major}'(으)로 성공적으로 변경되었습니다.`)
      } else {
        await fetchStudentApplications()
        alert('새 학과 원서 저장에 실패했습니다. 기존 원서만 삭제되었을 수 있으니 목록을 확인해 주세요.')
      }
    } catch (err) {
      console.error('학과 변경 실패:', err)
      alert('학과 변경 중 오류가 발생했습니다.')
    } finally {
      isSavingApp.value = false
    }
    return
  }

  const existing = appliedAppMap.value.get(`${deptItem.univ}\0${deptItem.major}`)

  if (existing) {
    await handleRemoveApplication(existing.id)
    return
  }

  isSavingApp.value = true
  const defaultTrack = resolveDefaultApplyType(deptItem)
  try {
    const res = await fetch(`${API_BASE}/api/applications`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        student_name: selectedStudent.value,
        univ: deptItem.univ,
        major: deptItem.major,
        apply_type: defaultTrack
      })
    })

    if (res.ok) {
      delete deptCache[deptItem.univ]
      await fetchStudentApplications()
      if (selectedUniv.value === deptItem.univ) {
        await fetchUnivDepartments(true)
      }
      if (formUniv.value === deptItem.univ) {
        await fetchFormMajors(true)
      }
    }
  } catch (err) {
    console.error('원서 추가 실패:', err)
  } finally {
    isSavingApp.value = false
  }
}

async function handleRemoveApplication(appId) {
  if (isSavingApp.value) return
  const targetApp = studentApplications.value.find(a => a.id === appId)
  const backupApp = targetApp ? { ...targetApp } : null
  isSavingApp.value = true
  try {
    const res = await fetch(`${API_BASE}/api/applications/${appId}`, { method: 'DELETE' })
    if (res.ok) {
      if (targetApp) delete deptCache[targetApp.univ]
      await fetchStudentApplications()
      if (targetApp && selectedUniv.value === targetApp.univ) {
        await fetchUnivDepartments(true)
      }
      if (targetApp && formUniv.value === targetApp.univ) {
        await fetchFormMajors(true)
      }
      // 💡 삭제 후 5초간 실행 취소(Undo) 스낵바 노출
      if (backupApp) {
        if (undoToast.value.timer) clearTimeout(undoToast.value.timer)
        undoToast.value = {
          show: true,
          message: `${backupApp.univ} ${backupApp.department || backupApp.major} (${backupApp.apply_type || backupApp.track || '학사'}) 원서가 삭제되었습니다.`,
          appData: backupApp,
          timer: setTimeout(() => {
            undoToast.value.show = false
            undoToast.value.appData = null
          }, 5000)
        }
      }
    }
  } catch (err) {
    console.error('원서 삭제 실패:', err)
  } finally {
    isSavingApp.value = false
  }
}

async function undoRemoveApplication() {
  if (!undoToast.value.appData || isSavingApp.value) return
  const app = undoToast.value.appData
  const targetStudent = app.student_name || selectedStudent.value
  if (undoToast.value.timer) clearTimeout(undoToast.value.timer)
  undoToast.value.show = false
  isSavingApp.value = true
  try {
    const res = await fetch(`${API_BASE}/api/applications`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        student_name: targetStudent,
        univ: app.univ,
        major: app.department || app.major,
        apply_type: app.apply_type || '학사',
        memo: app.memo || ''
      })
    })
    if (res.ok) {
      delete deptCache[app.univ]
      if (selectedStudent.value === targetStudent) {
        await fetchStudentApplications()
      }
      if (selectedUniv.value === app.univ) {
        await fetchUnivDepartments(true)
      }
      if (formUniv.value === app.univ) {
        await fetchFormMajors(true)
      }
    }
  } catch (err) {
    console.error('실행 취소 실패:', err)
  } finally {
    isSavingApp.value = false
    undoToast.value.appData = null
  }
}

async function applyWithSpecificType(deptItem, type) {
  if (deptItem.is_closed || isSavingApp.value || !selectedStudent.value) return
  hoveredMajorId.value = null

  const existing = appliedAppMap.value.get(`${deptItem.univ}\0${deptItem.major}`)

  if (existing) {
    if (existing.apply_type === type) {
      await handleRemoveApplication(existing.id)
    } else {
      const prevType = existing.apply_type
      existing.apply_type = type
      try {
        const patchRes = await fetch(`${API_BASE}/api/applications/${existing.id}/result`, {
          method: 'PATCH',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ apply_type: type })
        })
        if (patchRes.ok) {
          delete deptCache[existing.univ]
          if (selectedUniv.value === existing.univ) await fetchUnivDepartments(true)
          if (formUniv.value === existing.univ) await fetchFormMajors(true)
          if (type === '일반' || type === '학사') {
            await fetchStudentNote()
            syncPlacementTrackFromStudent()
          }
        } else {
          existing.apply_type = prevType
        }
      } catch (err) {
        existing.apply_type = prevType
        console.error('전형 변경 실패:', err)
      }
    }
    return
  }

  isSavingApp.value = true
  try {
    const res = await fetch(`${API_BASE}/api/applications`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        student_name: selectedStudent.value,
        univ: deptItem.univ,
        major: deptItem.major,
        apply_type: type
      })
    })
    if (res.ok) {
      delete deptCache[deptItem.univ]
      await fetchStudentApplications()
      if (selectedUniv.value === deptItem.univ) await fetchUnivDepartments(true)
      if (formUniv.value === deptItem.univ) await fetchFormMajors(true)
    }
  } catch (err) {
    console.error('원서 추가 실패:', err)
  } finally {
    isSavingApp.value = false
  }
}

async function uploadQuotaFile() {
  const fileEl = quotaFileInput.value
  if (!fileEl || !fileEl.files || fileEl.files.length === 0) {
    alert('업로드할 엑셀 파일을 선택해 주세요.')
    return
  }

  const formData = new FormData()
  formData.append('file', fileEl.files[0])
  isUploadingQuota.value = true

  try {
    const res = await fetch(`${API_BASE}/api/quota/upload`, {
      method: 'POST',
      body: formData
    })
    const result = await res.json().catch(() => ({}))
    if (res.ok) {
      alert(result.message)
      showQuotaModal.value = false
      fileEl.value = ''
      Object.keys(deptCache).forEach(k => delete deptCache[k])
      await fetchUnivList()
    } else {
      alert(result.detail || '업로드 중 오류가 발생했습니다.')
    }
  } catch (err) {
    console.error('모집요강 업로드 에러:', err)
    alert('서버 통신 중 오류가 발생했습니다.')
  } finally {
    isUploadingQuota.value = false
  }
}

// 3-2. 기출문제 성적 API 연동 함수
let lastStrategyPastExamFetchAt = 0
let strategyPastExamReqSeq = 0

async function fetchStudentPastExams({ quiet = false, targetStudent = selectedStudent.value } = {}) {
  if (!targetStudent) {
    studentPastExams.value = []
    return
  }
  const reqId = ++strategyPastExamReqSeq
  if (!quiet) {
    isLoadingPastExams.value = true
  }
  try {
    const res = await fetch(`${API_BASE}/api/student-past-exams?student_name=${encodeURIComponent(targetStudent)}`)
    if (res.ok) {
      const data = await res.json()
      if (reqId === strategyPastExamReqSeq && selectedStudent.value === targetStudent) {
        studentPastExams.value = data.scores || []
        lastStrategyPastExamFetchAt = Date.now()
      }
    }
  } catch (err) {
    console.error('기출 성적 조회 실패:', err)
  } finally {
    if (!quiet && reqId === strategyPastExamReqSeq) {
      isLoadingPastExams.value = false
    }
  }
}

function onSubScoreChange() {
  if (newPastExam.value.subject_type === '영+수') {
    const e = parseFloat(newPastExam.value.eng_score) || 0
    const m = parseFloat(newPastExam.value.math_score) || 0
    if (newPastExam.value.eng_score !== '' || newPastExam.value.math_score !== '') {
      newPastExam.value.my_score = Math.round((e + m) * 10) / 10
    }
  }
}

function handleTilesWheel(e) {
  const el = e.currentTarget
  if (!el) return
  if (el.scrollWidth > el.clientWidth && Math.abs(e.deltaY) > Math.abs(e.deltaX)) {
    el.scrollLeft += e.deltaY
    e.preventDefault()
  }
}

async function savePastExamScore() {
  if (!selectedStudent.value) {
    alert('학생을 먼저 선택해 주세요.')
    return
  }
  if (!formUniv.value) {
    alert('대학을 선택해 주세요.')
    return
  }

  // 영+수일 때 총점 미입력 시 영어+수학 자동 합산
  if (newPastExam.value.subject_type === '영+수') {
    if (newPastExam.value.my_score === '' && (newPastExam.value.eng_score !== '' || newPastExam.value.math_score !== '')) {
      const e = parseFloat(newPastExam.value.eng_score) || 0
      const m = parseFloat(newPastExam.value.math_score) || 0
      newPastExam.value.my_score = e + m
    }
  }

  if (newPastExam.value.my_score === '' || newPastExam.value.my_score === null || isNaN(Number(newPastExam.value.my_score))) {
    alert('내 총점을 올바르게 입력해 주세요.')
    return
  }
  isSavingExam.value = true
  try {
    const res = await fetch(`${API_BASE}/api/student-past-exams`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        student_name: selectedStudent.value,
        univ: formUniv.value,
        exam_year: Number(newPastExam.value.exam_year),
        subject_type: newPastExam.value.subject_type || '영어',
        my_score: Number(newPastExam.value.my_score),
        avg_score: newPastExam.value.avg_score !== '' && newPastExam.value.avg_score !== null ? Number(newPastExam.value.avg_score) : null,
        eng_score: newPastExam.value.eng_score !== '' && newPastExam.value.eng_score !== null ? Number(newPastExam.value.eng_score) : null,
        math_score: newPastExam.value.math_score !== '' && newPastExam.value.math_score !== null ? Number(newPastExam.value.math_score) : null,
        memo: newPastExam.value.memo || ''
      })
    })
    if (res.ok) {
      await fetchStudentPastExams()
      newPastExam.value.my_score = ''
      newPastExam.value.avg_score = ''
      newPastExam.value.eng_score = ''
      newPastExam.value.math_score = ''
      newPastExam.value.memo = ''
      showAddPastExamModal.value = false
    } else {
      const errData = await res.json().catch(() => ({}))
      alert('저장 실패: ' + (errData.detail || '오류가 발생했습니다.'))
    }
  } catch (err) {
    console.error('기출 점수 저장 실패:', err)
    alert('기출 점수 저장 중 오류가 발생했습니다.')
  } finally {
    isSavingExam.value = false
  }
}

async function deletePastExamScore(id) {
  if (!confirm('이 기출 점수를 삭제하시겠습니까?')) return
  try {
    const res = await fetch(`${API_BASE}/api/student-past-exams/${id}`, { method: 'DELETE' })
    if (res.ok) {
      await fetchStudentPastExams()
    }
  } catch (err) {
    console.error('기출 점수 삭제 실패:', err)
  }
}

function downloadPastExamTemplate() {
  window.open(`${API_BASE}/api/student-past-exams/sample-template`, '_blank')
}

async function uploadPastExamExcelFile() {
  const fileEl = pastExamFileInput.value
  if (!fileEl || !fileEl.files || fileEl.files.length === 0) {
    alert('업로드할 엑셀 파일을 선택해 주세요.')
    return
  }
  const formData = new FormData()
  formData.append('file', fileEl.files[0])
  if (selectedStudent.value) {
    formData.append('default_student', selectedStudent.value)
  }
  if (formUniv.value) {
    formData.append('default_univ', formUniv.value)
  }

  isUploadingPastExam.value = true
  try {
    const res = await fetch(`${API_BASE}/api/student-past-exams/upload-excel`, {
      method: 'POST',
      body: formData
    })
    const result = await res.json().catch(() => ({}))
    if (res.ok) {
      alert(result.message)
      showPastExamExcelModal.value = false
      fileEl.value = ''
      await fetchStudentPastExams()
    } else {
      alert(result.detail || '기출 엑셀 업로드 중 오류가 발생했습니다.')
    }
  } catch (err) {
    console.error('기출 엑셀 업로드 에러:', err)
    alert('서버 통신 중 오류가 발생했습니다.')
  } finally {
    isUploadingPastExam.value = false
  }
}

function getSubjClass(subj) {
  if (subj === '수학') return 'subj-math'
  if (subj === '영+수') return 'subj-both'
  return 'subj-eng'
}

/* =====================================================================
   🖨️ 지원 대학:학과 상담표 인쇄 및 PNG 이미지 생성 로직
   ===================================================================== */
function openPrintModal() {
  if (!selectedStudent.value) {
    alert('학생을 먼저 선택해 주세요.')
    return
  }
  if (studentApplications.value.length === 0) {
    alert('지원 담긴 대학이 없습니다. 먼저 대학과 학과를 담아주세요.')
    return
  }
  copySlipSuccess.value = ''
  showPrintSlipModal.value = true
}

function closePrintModal() {
  showPrintSlipModal.value = false
}

function drawSlipToCanvas() {
  const items = printDisplayList.value
  if (!items || items.length === 0) return null

  const scale = 2
  const width = 640
  const rowH = 38
  const headerH = 135
  const footerH = 50
  const height = headerH + items.length * rowH + footerH

  const canvas = document.createElement('canvas')
  canvas.width = width * scale
  canvas.height = height * scale
  const ctx = canvas.getContext('2d')
  ctx.scale(scale, scale)

  const FONT = 'SUIT, -apple-system, BlinkMacSystemFont, Pretendard, "Malgun Gothic", sans-serif'

  // 1. 전체 배경
  ctx.fillStyle = '#ffffff'
  ctx.fillRect(0, 0, width, height)

  // 상단 로열 블루 악센트 바
  const grad = ctx.createLinearGradient(0, 0, width, 0)
  grad.addColorStop(0, '#1d4ed8')
  grad.addColorStop(1, '#3b82f6')
  ctx.fillStyle = grad
  ctx.fillRect(0, 0, width, 6)

  // 2. 카테고리 태그 및 출력일
  ctx.fillStyle = '#eff6ff'
  if (ctx.roundRect) {
    ctx.beginPath()
    ctx.roundRect(40, 22, 130, 22, 4)
    ctx.fill()
  } else {
    ctx.fillRect(40, 22, 130, 22)
  }
  ctx.fillStyle = '#1d4ed8'
  ctx.font = `bold 11px ${FONT}`
  ctx.fillText('2026 편입 지원 상담표', 48, 37)

  ctx.fillStyle = '#94a3b8'
  ctx.font = `12px ${FONT}`
  ctx.textAlign = 'right'
  ctx.fillText(`출력일자: ${todayFormattedStr.value}`, width - 40, 37)
  ctx.textAlign = 'left'

  // 3. 타이틀
  ctx.fillStyle = '#0f172a'
  ctx.font = `bold 22px ${FONT}`
  ctx.fillText('지원 대학 · 학과 리스트', 40, 72)

  // 4. 학생 정보 메타 요약 줄
  ctx.fillStyle = '#475569'
  ctx.font = `13.5px ${FONT}`
  ctx.fillText('학생명: ', 40, 98)
  ctx.fillStyle = '#0f172a'
  ctx.font = `bold 14px ${FONT}`
  ctx.fillText(`${selectedStudent.value} 학생`, 85, 98)

  ctx.fillStyle = '#cbd5e1'
  ctx.font = `13px ${FONT}`
  ctx.fillText('|', 165, 98)

  ctx.fillStyle = '#475569'
  ctx.font = `13.5px ${FONT}`
  ctx.fillText('지원 대학: ', 180, 98)
  ctx.fillStyle = '#2563eb'
  ctx.font = `bold 14px ${FONT}`
  ctx.fillText(`총 ${studentApplications.value.length}개교`, 245, 98)

  if (studentProfile.value && studentProfile.value.pref_major_1) {
    ctx.fillStyle = '#cbd5e1'
    ctx.font = `13px ${FONT}`
    ctx.fillText('|', 320, 98)
    ctx.fillStyle = '#475569'
    ctx.font = `13.5px ${FONT}`
    ctx.fillText('1순위 희망: ', 335, 98)
    ctx.fillStyle = '#1e293b'
    ctx.font = `bold 13.5px ${FONT}`
    ctx.fillText(`${studentProfile.value.pref_major_1}`, 405, 98)
  }

  // 구분선
  ctx.strokeStyle = '#e2e8f0'
  ctx.lineWidth = 1
  ctx.beginPath()
  ctx.moveTo(40, 112)
  ctx.lineTo(width - 40, 112)
  ctx.stroke()

  // 5. 테이블 헤더
  const tableX = 40
  const tableW = width - 80
  const headY = 120
  const headH = 28
  ctx.fillStyle = '#f1f5f9'
  ctx.fillRect(tableX, headY, tableW, headH)
  ctx.strokeStyle = '#cbd5e1'
  ctx.strokeRect(tableX, headY, tableW, headH)

  ctx.fillStyle = '#475569'
  ctx.font = `bold 12px ${FONT}`
  ctx.fillText('No.', tableX + 14, headY + 19)
  ctx.fillText('지원 학교', tableX + 54, headY + 19)
  ctx.fillText(':', tableX + 215, headY + 19)
  ctx.fillText('지원 학과', tableX + 235, headY + 19)

  // 6. 테이블 행 (Rows)
  const startRowY = headY + headH
  items.forEach((item, idx) => {
    const rY = startRowY + idx * rowH
    // 교차 배경
    if (idx % 2 === 1) {
      ctx.fillStyle = '#f8fafc'
      ctx.fillRect(tableX, rY, tableW, rowH)
    }

    // 하단 구분선
    ctx.strokeStyle = '#f1f5f9'
    ctx.beginPath()
    ctx.moveTo(tableX, rY + rowH)
    ctx.lineTo(tableX + tableW, rY + rowH)
    ctx.stroke()

    // No.
    ctx.fillStyle = item.isApplied ? '#64748b' : '#cbd5e1'
    ctx.font = `600 12px ${FONT}`
    ctx.fillText(String(idx + 1).padStart(2, '0'), tableX + 14, rY + 24)

    // 학교
    ctx.fillStyle = item.isApplied ? '#0f172a' : '#94a3b8'
    ctx.font = item.isApplied ? `bold 13.5px ${FONT}` : `13px ${FONT}`
    ctx.fillText(item.displayUniv, tableX + 54, rY + 24)

    // 콜론 :
    ctx.fillStyle = '#cbd5e1'
    ctx.font = `bold 13px ${FONT}`
    ctx.fillText(':', tableX + 215, rY + 24)

    // 학과
    if (item.is_closed) {
      ctx.fillStyle = '#dc2626'
    } else {
      ctx.fillStyle = item.isApplied ? '#1d4ed8' : '#cbd5e1'
    }
    ctx.font = item.isApplied ? `bold 13.5px ${FONT}` : `13px ${FONT}`
    ctx.fillText(item.displayMajor, tableX + 235, rY + 24)
  })

  // 테이블 외곽 테두리
  ctx.strokeStyle = '#cbd5e1'
  ctx.lineWidth = 1
  ctx.strokeRect(tableX, headY, tableW, headH + items.length * rowH)

  // 7. 하단 안내 문구
  const footY = height - 20
  ctx.fillStyle = '#94a3b8'
  ctx.font = `11px ${FONT}`
  ctx.fillText('※ 원서 접수 시 대학별 공식 모집요강 및 전형 일정을 반드시 재확인하시기 바랍니다.', 40, footY)

  return canvas
}

function downloadSlipAsPNG() {
  const canvas = drawSlipToCanvas()
  if (!canvas) return
  const dateStr = new Date().toISOString().slice(0, 10).replace(/-/g, '')
  const link = document.createElement('a')
  link.download = `${selectedStudent.value}_2026편입지원_${dateStr}.png`
  link.href = canvas.toDataURL('image/png')
  link.click()
}

async function copySlipToClipboard() {
  const canvas = drawSlipToCanvas()
  if (!canvas) return
  try {
    canvas.toBlob(async blob => {
      if (!blob) return
      try {
        await navigator.clipboard.write([
          new ClipboardItem({ 'image/png': blob })
        ])
        copySlipSuccess.value = '이미지가 클립보드에 복사되었습니다! (Ctrl+V로 카톡/문서에 붙여넣기)'
      } catch (clipErr) {
        downloadSlipAsPNG()
        copySlipSuccess.value = '클립보드 보안 제한으로 인해 PNG 파일로 자동 다운로드되었습니다.'
      }
      if (copySlipTimer) clearTimeout(copySlipTimer)
      copySlipTimer = setTimeout(() => {
        copySlipSuccess.value = ''
      }, 3500)
    }, 'image/png')
  } catch (err) {
    downloadSlipAsPNG()
  }
}

async function copyTextList() {
  const items = printDisplayList.value
  if (!items || items.length === 0) return
  const todayStr = new Date().toLocaleDateString('ko-KR', { year: 'numeric', month: '2-digit', day: '2-digit' })
  const lines = [
    `[2026학년도 편입 지원 대학 · 학과 리스트]`,
    `학생명: ${selectedStudent.value} (총 ${studentApplications.value.length}개교 지원)`,
    `출력일자: ${todayStr}`,
    '----------------------------------------'
  ]
  items.forEach((item, idx) => {
    const num = String(idx + 1).padStart(2, '0')
    lines.push(`${num}. ${item.displayUniv} : ${item.displayMajor}`)
  })
  lines.push('----------------------------------------')
  try {
    await navigator.clipboard.writeText(lines.join('\n'))
    copySlipSuccess.value = '텍스트가 복사되었습니다! (카카오톡에 바로 붙여넣기 가능)'
    if (copySlipTimer) clearTimeout(copySlipTimer)
    copySlipTimer = setTimeout(() => {
      copySlipSuccess.value = ''
    }, 3500)
  } catch (err) {
    console.error('클립보드 텍스트 복사 실패:', err)
  }
}

function printSlip() {
  window.print()
}

// =====================================================================
// 🔐 선생님 전용 스텔스 배치참고표 (0: 완전숨김 / 1: 무표시 순위정렬 / 2: 전체순위표)
// =====================================================================
const stealthPlacementMode = ref(0)
const placementApplyType = ref('학사') // '학사' | '일반'
const placementSortMode = ref('default') // 'default' | 'asc' | 'desc'
const placementRankList = ref([])
const hasLoadedPlacementRanks = ref(false)

const showPlacementManageModal = ref(false)
const placementModalTab = ref('excel') // 'excel' | 'list' | 'paste'
const placementFilterUniv = ref('ALL')
const placementFilterDept = ref('ALL')
const placementFilterType = ref('ALL')
const placementExcelInput = ref(null)
const placementExcelDefaultDept = ref('')
const placementExcelDefaultType = ref('')
const placementPasteText = ref('')
const placementReplaceAll = ref(false)
const isSavingPlacement = ref(false)
const placementModalStatus = ref('')

function getMajorApplicantTooltip(deptItem) {
  const apps = getCombinedApplicants(deptItem)
  if (apps.length === 0) return ''
  return apps
    .map(a => `${a.student_name}(${a.type || '학사'}${a.is_sub_group ? '·학부통합' : ''})`)
    .join(', ')
}

function cleanUnivForPlacement(name) {
  if (!name) return ''
  return String(name)
    .trim()
    .replace(/여대(?=\(|$)/g, '여자')
    .replace(/대학교|대학/g, '')
    .replace(/\s+/g, '')
    .toLowerCase()
}

function normalizeMajorForRank(major) {
  if (!major) return ''
  return String(major)
    .replace(/\(.*?\)/g, '')
    .replace(/[·\-\s_/&,]/g, '')
    .replace(/(학부|학과|전공)$/g, '')
    .trim()
    .toLowerCase()
}

function normalizeDeptForRank(dept) {
  if (!dept) return ''
  const s = String(dept).trim()
  if (s.includes('자연') || s.includes('이공')) return '자연'
  if (s.includes('인문') || s.includes('상경') || s.includes('사회')) return '인문'
  return s
}

function normalizeApplyTypeForRank(applyType) {
  const s = String(applyType || '').trim()
  if (s.includes('일반') && !s.includes('학사')) return '일반'
  return '학사'
}

function setPlacementApplyType(type) {
  placementApplyType.value = normalizeApplyTypeForRank(type)
}

function syncPlacementTrackFromStudent() {
  if (studentProfile.value?.track === '학사' || studentProfile.value?.track === '일반') {
    placementApplyType.value = studentProfile.value.track
    return
  }
  const apps = studentApplications.value || []
  if (apps.length === 0) {
    placementApplyType.value = '학사'
    return
  }
  let hacCount = 0
  let genCount = 0
  for (const app of apps) {
    if (normalizeApplyTypeForRank(app.apply_type) === '일반') genCount++
    else hacCount++
  }
  placementApplyType.value = (genCount > 0 && genCount > hacCount) ? '일반' : '학사'
}

async function fetchPlacementRanks(force = false) {
  if (hasLoadedPlacementRanks.value && !force) return
  try {
    const res = await fetch(`${API_BASE}/api/placement-ranks`)
    if (res.ok) {
      const data = await res.json()
      placementRankList.value = Array.isArray(data.items) ? data.items : []
      hasLoadedPlacementRanks.value = true
    }
  } catch (err) {
    console.error('배치참고표 조회 오류:', err)
  }
}

const placementLookup = computed(() => {
  const exactMap = new Map()
  const normMap = new Map()
  const byUnivDeptType = new Map()

  for (const item of placementRankList.value) {
    const uKeys = [cleanUnivForPlacement(item.univ)]
    // 캠퍼스 없는 레거시 이름과 매칭될 수 있도록 서울/죽전 등 기본 캠퍼스가 아닌 경우 제외하거나 괄호없는 키는 fallback만 등록
    const uBase = cleanUnivForMatching(item.univ).replace(/여대$/g, '여자').toLowerCase()
    const dClean = normalizeDeptForRank(item.dept)
    const tClean = normalizeApplyTypeForRank(item.apply_type)
    const mRaw = String(item.major || '').trim().toLowerCase()
    const mNorm = normalizeMajorForRank(item.major)

    for (const uk of uKeys) {
      exactMap.set(`${uk}|${dClean}|${tClean}|${mRaw}`, item)
      if (!exactMap.has(`${uk}||${tClean}|${mRaw}`)) {
        exactMap.set(`${uk}||${tClean}|${mRaw}`, item)
      }
      if (mNorm) {
        normMap.set(`${uk}|${dClean}|${tClean}|${mNorm}`, item)
        if (!normMap.has(`${uk}||${tClean}|${mNorm}`)) {
          normMap.set(`${uk}||${tClean}|${mNorm}`, item)
        }
      }
      const bucketKey = `${uk}|${dClean}|${tClean}`
      if (!byUnivDeptType.has(bucketKey)) byUnivDeptType.set(bucketKey, [])
      byUnivDeptType.get(bucketKey).push({ item, mNorm })
    }

    // 괄호 없는 대학명(예: '한양대학교') 폴백 등록 (단, 글로벌/ERICA/천안/세종 등은 별도 캠퍼스므로 섞지 않음)
    if (!/\((글로벌|erica|천안|세종)\)/i.test(String(item.univ || '')) && uBase && !uKeys.includes(uBase)) {
      if (!exactMap.has(`${uBase}|${dClean}|${tClean}|${mRaw}`)) {
        exactMap.set(`${uBase}|${dClean}|${tClean}|${mRaw}`, item)
      }
      if (mNorm && !normMap.has(`${uBase}|${dClean}|${tClean}|${mNorm}`)) {
        normMap.set(`${uBase}|${dClean}|${tClean}|${mNorm}`, item)
      }
      const baseBucketKey = `${uBase}|${dClean}|${tClean}`
      if (!byUnivDeptType.has(baseBucketKey)) byUnivDeptType.set(baseBucketKey, [])
      byUnivDeptType.get(baseBucketKey).push({ item, mNorm })
    }
  }

  return { exactMap, normMap, byUnivDeptType }
})

function computePlacementRank(univ, major, dept = '', applyType = '일반') {
  if (!univ || !major || placementRankList.value.length === 0) return null
  const uClean = cleanUnivForPlacement(univ)
  const dClean = normalizeDeptForRank(dept)
  const tClean = normalizeApplyTypeForRank(applyType)
  const mRaw = String(major).trim().toLowerCase()
  const mNorm = normalizeMajorForRank(major)
  const { exactMap, normMap, byUnivDeptType } = placementLookup.value

  const uCandidates = [uClean]
  if (!/\([^)]+\)/.test(String(univ))) {
    const uBase = cleanUnivForMatching(univ).replace(/여대$/g, '여자').toLowerCase()
    if (uBase && uBase !== uClean) uCandidates.push(uBase)
  }

  const normCandidates = [mNorm]
  if (uClean === '성균관' && mNorm === '컴퓨터공학') {
    normCandidates.push('소프트웨어')
  }

  for (const uk of uCandidates) {
    // 1. 정확 일치
    if (dClean && exactMap.has(`${uk}|${dClean}|${tClean}|${mRaw}`)) {
      return exactMap.get(`${uk}|${dClean}|${tClean}|${mRaw}`)
    }
    if (exactMap.has(`${uk}||${tClean}|${mRaw}`)) {
      return exactMap.get(`${uk}||${tClean}|${mRaw}`)
    }

    // 2. 정규화(학부/학과/괄호/기호 제거) 일치
    for (const nc of normCandidates) {
      if (!nc) continue
      if (dClean && normMap.has(`${uk}|${dClean}|${tClean}|${nc}`)) {
        return normMap.get(`${uk}|${dClean}|${tClean}|${nc}`)
      }
      if (normMap.has(`${uk}||${tClean}|${nc}`)) {
        return normMap.get(`${uk}||${tClean}|${nc}`)
      }

      // 3. 동일 대학·계열·전형구분 내 부분 일치 (예체능 등은 인문/자연 폴백)
      const buckets = []
      if (dClean && (dClean === '인문' || dClean === '자연')) {
        buckets.push(byUnivDeptType.get(`${uk}|${dClean}|${tClean}`) || [])
      } else {
        if (dClean) buckets.push(byUnivDeptType.get(`${uk}|${dClean}|${tClean}`) || [])
        buckets.push(byUnivDeptType.get(`${uk}|인문|${tClean}`) || [])
        buckets.push(byUnivDeptType.get(`${uk}|자연|${tClean}`) || [])
      }

      for (const bucket of buckets) {
        const hit = bucket.find(
          b => b.mNorm && b.mNorm.length >= 2 && (b.mNorm.includes(nc) || nc.includes(b.mNorm))
        )
        if (hit) return hit.item
      }
    }
  }
  return null
}

const resolvedPlacementRankMap = computed(() => {
  const map = new Map()
  if (stealthPlacementMode.value !== 2 || placementRankList.value.length === 0) return map
  const resolveAndSet = (univ, major, dept, applyType) => {
    if (!univ || !major) return
    const dClean = normalizeDeptForRank(dept)
    const tClean = normalizeApplyTypeForRank(applyType)
    const key = `${univ}\0${major}\0${dClean}\0${tClean}`
    if (!map.has(key)) {
      map.set(key, computePlacementRank(univ, major, dept, applyType))
    }
  }
  const activeTrack = placementApplyType.value
  for (const d of formMajorList.value) {
    resolveAndSet(d.univ, d.major, d.dept, activeTrack)
  }
  for (const d of globalSearchResults.value) {
    resolveAndSet(d.univ, d.major, d.dept, activeTrack)
  }
  const fallbackTrack = studentProfile.value?.track || '학사'
  for (const app of studentApplications.value) {
    resolveAndSet(app.univ, app.major, '', activeTrack)
    resolveAndSet(app.univ, app.major, '', app.apply_type || fallbackTrack)
  }
  return map
})

function getPlacementRank(univ, major, dept = '', applyType = '일반') {
  if (!univ || !major || placementRankList.value.length === 0) return null
  if (stealthPlacementMode.value === 2) {
    const dClean = normalizeDeptForRank(dept)
    const tClean = normalizeApplyTypeForRank(applyType)
    const key = `${univ}\0${major}\0${dClean}\0${tClean}`
    if (resolvedPlacementRankMap.value.has(key)) {
      return resolvedPlacementRankMap.value.get(key)
    }
  }
  return computePlacementRank(univ, major, dept, applyType)
}

function getPlacementTooltip(rankObj) {
  if (!rankObj) return ''
  const tLabel = rankObj.apply_type || '일반'
  const parts = [`${rankObj.dept}·${tLabel} 배치 ${rankObj.rank_order}위 (${rankObj.major})`]
  if (rankObj.score_band) parts.push(`참고: ${rankObj.score_band}`)
  if (rankObj.note) parts.push(rankObj.note)
  return parts.join(' · ')
}

const currentUnivPlacementGroups = computed(() => {
  if (!formUniv.value || placementRankList.value.length === 0) {
    return { hum: [], nat: [] }
  }
  const uClean = cleanUnivForPlacement(formUniv.value)
  const tClean = normalizeApplyTypeForRank(placementApplyType.value)
  const filtered = placementRankList.value.filter(
    r => cleanUnivForPlacement(r.univ) === uClean && normalizeApplyTypeForRank(r.apply_type) === tClean
  )
  const hum = filtered.filter(r => normalizeDeptForRank(r.dept) === '인문').sort((a, b) => a.rank_order - b.rank_order)
  const nat = filtered.filter(r => normalizeDeptForRank(r.dept) === '자연').sort((a, b) => a.rank_order - b.rank_order)
  return { hum, nat }
})

const currentUnivPlacementGutter = computed(() => {
  const groupByRank = (list) => {
    const out = []
    const map = new Map()
    for (const item of list) {
      if (!map.has(item.rank_order)) {
        const entry = { rank_order: item.rank_order, majors: [] }
        map.set(item.rank_order, entry)
        out.push(entry)
      }
      map.get(item.rank_order).majors.push(item.major)
    }
    return out.map(g => ({
      rank_order: g.rank_order,
      text: g.majors.join(' · ')
    }))
  }
  return {
    hum: groupByRank(currentUnivPlacementGroups.value.hum),
    nat: groupByRank(currentUnivPlacementGroups.value.nat)
  }
})

const filteredPlacementModalRows = computed(() => {
  return placementRankList.value.filter(item => {
    const matchUniv = placementFilterUniv.value === 'ALL' || cleanUnivForPlacement(item.univ) === cleanUnivForPlacement(placementFilterUniv.value)
    const matchDept = placementFilterDept.value === 'ALL' || normalizeDeptForRank(item.dept) === placementFilterDept.value
    const matchType = placementFilterType.value === 'ALL' || normalizeApplyTypeForRank(item.apply_type) === placementFilterType.value
    return matchUniv && matchDept && matchType
  })
})

function cycleStealthPlacementMode() {
  if (!hasLoadedPlacementRanks.value) {
    fetchPlacementRanks()
  }
  const next = (stealthPlacementMode.value + 1) % 3
  stealthPlacementMode.value = next
  if (next === 0) {
    placementSortMode.value = 'default'
  }
}

function hideStealthMode() {
  stealthPlacementMode.value = 0
  placementSortMode.value = 'default'
}

function openPlacementManageModal() {
  fetchPlacementRanks()
  placementModalStatus.value = ''
  if (formUniv.value) {
    placementFilterUniv.value = formUniv.value
  }
  showPlacementManageModal.value = true
}

async function downloadPlacementTemplate() {
  try {
    const res = await fetch(`${API_BASE}/api/placement-ranks/sample-template`)
    if (!res.ok) {
      placementModalStatus.value = '양식 다운로드에 실패했습니다.'
      return
    }
    const blob = await res.blob()
    const url = URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = url
    link.download = 'placement_reference_template.xlsx'
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
    URL.revokeObjectURL(url)
  } catch (err) {
    console.error('배치표 양식 다운로드 오류:', err)
    placementModalStatus.value = '양식 다운로드 중 서버 오류가 발생했습니다.'
  }
}

async function uploadPlacementExcelFile() {
  const fileEl = placementExcelInput.value
  if (!fileEl || !fileEl.files || fileEl.files.length === 0) {
    placementModalStatus.value = '업로드할 엑셀 파일을 선택해 주세요.'
    return
  }

  const formData = new FormData()
  formData.append('file', fileEl.files[0])
  formData.append('default_dept', placementExcelDefaultDept.value || '')
  formData.append('default_apply_type', placementExcelDefaultType.value || '')
  formData.append('replace_all', placementReplaceAll.value ? 'true' : 'false')

  isSavingPlacement.value = true
  placementModalStatus.value = ''
  try {
    const res = await fetch(`${API_BASE}/api/placement-ranks/upload-excel`, {
      method: 'POST',
      body: formData
    })
    const data = await res.json().catch(() => ({}))
    if (res.ok) {
      placementModalStatus.value = data.message || '엑셀 업로드가 완료되었습니다.'
      fileEl.value = ''
      placementReplaceAll.value = false
      await fetchPlacementRanks(true)
      placementModalTab.value = 'list'
    } else {
      placementModalStatus.value = data.detail || '엑셀 처리 중 오류가 발생했습니다.'
    }
  } catch (err) {
    console.error('배치표 엑셀 업로드 오류:', err)
    placementModalStatus.value = '서버 통신 오류가 발생했습니다.'
  } finally {
    isSavingPlacement.value = false
  }
}

async function submitPlacementPaste() {
  const lines = placementPasteText.value.split(/\r?\n/).map(l => l.trim()).filter(Boolean)
  if (lines.length === 0) return

  const items = []
  for (const line of lines) {
    const cols = line.includes('\t')
      ? line.split('\t').map(s => s.trim())
      : line.split(',').map(s => s.trim())
    if (cols.length < 4) continue

    let univRaw = ''
    let deptRaw = ''
    let typeRaw = '일반'
    let majorRaw = ''
    let rankRaw = ''
    let noteRaw = ''

    const col2 = cols[2] || ''
    const isExplicitType = col2.includes('일반') || col2.includes('학사')
    const col4Numeric = cols.length >= 5 && /^\d+$/.test(String(cols[4]).replace(/위$/, '').trim())

    if (cols.length >= 5 && (isExplicitType || col4Numeric)) {
      ;[univRaw, deptRaw, typeRaw, majorRaw, rankRaw, noteRaw = ''] = cols
    } else {
      ;[univRaw, deptRaw, majorRaw, rankRaw, noteRaw = ''] = cols
    }

    const rankNum = parseInt(String(rankRaw).replace(/[^0-9]/g, ''), 10)
    if (!univRaw || !majorRaw || !Number.isFinite(rankNum) || rankNum < 1) continue

    items.push({
      univ: univRaw,
      dept: normalizeDeptForRank(deptRaw) || '인문',
      apply_type: normalizeApplyTypeForRank(typeRaw),
      major: majorRaw,
      rank_order: rankNum,
      score_band: '',
      note: noteRaw
    })
  }

  if (items.length === 0) {
    placementModalStatus.value = '파싱 가능한 행이 없습니다. (형식: 대학명, 계열, 구분, 학과명, 순위)'
    return
  }

  isSavingPlacement.value = true
  placementModalStatus.value = ''
  try {
    const res = await fetch(`${API_BASE}/api/placement-ranks/batch`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        items,
        replace_all: placementReplaceAll.value
      })
    })
    const data = await res.json().catch(() => ({}))
    if (res.ok) {
      placementModalStatus.value = data.message || `${items.length}건 저장 완료`
      placementPasteText.value = ''
      placementReplaceAll.value = false
      await fetchPlacementRanks(true)
      placementModalTab.value = 'list'
    } else {
      placementModalStatus.value = data.detail || '저장 중 오류가 발생했습니다.'
    }
  } catch (err) {
    console.error('배치표 일괄 저장 오류:', err)
    placementModalStatus.value = '서버 통신 오류가 발생했습니다.'
  } finally {
    isSavingPlacement.value = false
  }
}

async function deletePlacementItem(itemId) {
  try {
    const res = await fetch(`${API_BASE}/api/placement-ranks/${itemId}`, { method: 'DELETE' })
    if (res.ok) {
      placementRankList.value = placementRankList.value.filter(i => i.id !== itemId)
    }
  } catch (err) {
    console.error('배치표 항목 삭제 오류:', err)
  }
}

function handleStealthKeydown(e) {
  // Ctrl + Shift + . : 배치참고표 관리 모달 바로 열기
  if ((e.ctrlKey || e.metaKey) && e.shiftKey && (e.key === '.' || e.code === 'Period')) {
    e.preventDefault()
    openPlacementManageModal()
    return
  }
  // Ctrl + . 또는 Alt + . : 스텔스 배치표 3단계 순환 (0: 숨김 -> 1: 무표시정렬 -> 2: 전체표 -> 0)
  if (((e.ctrlKey || e.metaKey || e.altKey) && !e.shiftKey) && (e.key === '.' || e.code === 'Period')) {
    e.preventDefault()
    cycleStealthPlacementMode()
    return
  }
  // Alt + 1 / Alt + 2 : 스텔스 배치표 학사/일반 트랙 무표시 전환
  if (e.altKey && !e.ctrlKey && !e.metaKey && !e.shiftKey && stealthPlacementMode.value > 0) {
    if (e.key === '1' || e.code === 'Digit1') {
      e.preventDefault()
      setPlacementApplyType('학사')
      return
    }
    if (e.key === '2' || e.code === 'Digit2') {
      e.preventDefault()
      setPlacementApplyType('일반')
      return
    }
  }
  // Esc : 모달이 닫혀 있을 때 즉시 0단계(완전 숨김)로 복귀
  if (e.key === 'Escape' && !showPlacementManageModal.value && stealthPlacementMode.value !== 0) {
    hideStealthMode()
  }
}

function syncCalendarNow() {
  const now = Date.now()
  if (Math.floor(now / 60000) !== Math.floor(calendarNowMs.value / 60000)) {
    calendarNowMs.value = now
  }
}

function refreshStrategyPastExamsOnFocus() {
  syncCalendarNow()
  if (currentTab.value !== 'student' || !selectedStudent.value || isSavingExam.value) return
  if (Date.now() - lastStrategyPastExamFetchAt < 2500) return
  fetchStudentPastExams({ quiet: true })
}

function handleStrategyVisibilityRefresh() {
  if (!document.hidden) {
    refreshStrategyPastExamsOnFocus()
  }
}

let hasMountedStrategy = false

onMounted(async () => {
  window.addEventListener('keydown', handleStealthKeydown)
  window.addEventListener('focus', refreshStrategyPastExamsOnFocus)
  document.addEventListener('visibilitychange', handleStrategyVisibilityRefresh)
  calendarClockTimer = setInterval(syncCalendarNow, 60000)
  isInitialLoading.value = true
  try {
    await Promise.all([
      fetchAllowedStudents(),
      fetchUnivList()
    ])
  } finally {
    isInitialLoading.value = false
    hasMountedStrategy = true
  }
})

onActivated(async () => {
  syncCalendarNow()
  if (!hasMountedStrategy) return
  const targetStudent = selectedStudent.value
  const reqSeq = studentReqSeq
  const beforeApps = JSON.stringify(
    studentApplications.value.map(a => [a.id, a.univ, a.major, a.apply_type, a.apply_tier, a.pass_status])
  )
  await Promise.all([
    targetStudent ? fetchStudentApplications(targetStudent, reqSeq) : Promise.resolve(),
    targetStudent ? fetchStudentNote(targetStudent, reqSeq) : Promise.resolve(),
    targetStudent ? fetchStudentPastExams({ quiet: true, targetStudent }) : Promise.resolve()
  ])
  const afterApps = JSON.stringify(
    studentApplications.value.map(a => [a.id, a.univ, a.major, a.apply_type, a.apply_tier, a.pass_status])
  )
  if (beforeApps !== afterApps) {
    Object.keys(deptCache).forEach(k => delete deptCache[k])
    await Promise.all([
      selectedUniv.value ? fetchUnivDepartments(true) : Promise.resolve(),
      formUniv.value ? fetchFormMajors(true) : Promise.resolve()
    ])
  }
})

onUnmounted(() => {
  window.removeEventListener('keydown', handleStealthKeydown)
  window.removeEventListener('focus', refreshStrategyPastExamsOnFocus)
  document.removeEventListener('visibilitychange', handleStrategyVisibilityRefresh)
  if (calendarClockTimer) clearInterval(calendarClockTimer)
  if (globalSearchTimer) clearTimeout(globalSearchTimer)
  if (noteSaveTimer) clearTimeout(noteSaveTimer)
  if (profileSaveTimer) clearTimeout(profileSaveTimer)
  if (trackSwitchFeedbackTimer) clearTimeout(trackSwitchFeedbackTimer)
  if (undoToast.value.timer) clearTimeout(undoToast.value.timer)
  if (copySlipTimer) clearTimeout(copySlipTimer)
  if (popoverLeaveTimer) clearTimeout(popoverLeaveTimer)
})
</script>

<style scoped src="../styles/ApplicationStrategy.css"></style>
