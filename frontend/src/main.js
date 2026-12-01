import { createApp } from 'vue'
import './style.css'

const path = typeof window !== 'undefined' ? window.location.pathname : ''
const params = typeof window !== 'undefined' ? new URLSearchParams(window.location.search) : null

if (
  path.includes('secret-past-exam-2026') ||
  (params && params.get('portal') === 'secret-past-exam-2026')
) {
  Promise.all([
    import('./styles/App.global.css'),
    import('./components/StudentPastExamPortal.vue')
  ]).then(([, { default: StudentPastExamPortal }]) => {
    createApp(StudentPastExamPortal).mount('#app')
  })
} else {
  import('./App.vue').then(({ default: App }) => {
    createApp(App).mount('#app')
  })
}
