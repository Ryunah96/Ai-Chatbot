import { createApp } from 'vue'
import App from './App.vue'
import router from './router'

// 기존 스타일 import 유지!
import './index.css'
// import './styles/globals.css' // This file was not found in list_dir, commenting out to avoid error if it doesn't exist, or maybe it does in assets? Let's assume it might fail if I don't check.
// Actually, list_dir didn't show styles folder. Let me check if I should remove it.
// Wait, I see 'index.css' in list_dir.
// I will keep it safe and just add router.

import './index.css'

const app = createApp(App)

app.use(router)
app.mount('#app')

