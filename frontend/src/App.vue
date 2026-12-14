<template>
  <div class="min-h-screen bg-gray-100 p-4 max-w-md mx-auto">
    <!-- Écran de Login -->
    <div v-if="!token" class="bg-white p-6 rounded-xl shadow-md mt-10">
      <h1 class="text-2xl font-bold mb-4 text-center text-gray-800">🔥 Suivi Poêle</h1>
      <input v-model="username" placeholder="Utilisateur" class="w-full p-3 border border-gray-300 rounded-lg mb-3" />
      <input v-model="password" type="password" placeholder="Mot de passe" class="w-full p-3 border border-gray-300 rounded-lg mb-4" @keyup.enter="login" />
      <button @click="login" class="w-full bg-blue-600 text-white p-3 rounded-lg font-bold">Se connecter</button>
      <p v-if="loginError" class="text-red-500 text-sm mt-2 text-center">{{ loginError }}</p>
    </div>

    <!-- App principale -->
    <div v-else class="space-y-4">
      <!-- En-tête -->
      <div class="bg-white p-4 rounded-xl shadow-md text-center">
        <h2 class="text-xl font-bold text-gray-800">🔥 Suivi Poêle</h2>
        <p class="text-sm text-gray-500">{{ new Date().toLocaleString('fr-FR') }}</p>
      </div>

      <!-- Navigation Saisie / Dashboard -->
      <div class="flex gap-2">
        <button @click="showDashboard = false"
                :class="!showDashboard ? 'bg-orange-500 text-white' : 'bg-white text-gray-700'"
                class="flex-1 p-3 rounded-xl shadow font-bold">
          ⚡ Saisie
        </button>
        <button @click="openDashboard"
                :class="showDashboard ? 'bg-purple-600 text-white' : 'bg-white text-gray-700'"
                class="flex-1 p-3 rounded-xl shadow font-bold">
          📊 Dashboard
        </button>
      </div>

      <!-- ============ ÉCRAN SAISIE ============ -->
      <div v-if="!showDashboard" class="space-y-4">
        <div class="grid grid-cols-2 gap-4">
          <button @click="quickAction('allumage', 'P1', 21)" class="bg-orange-500 text-white p-6 rounded-xl shadow-lg font-bold active:scale-95 transition flex flex-col items-center gap-2">
            <span class="text-3xl">🔥</span> ALLUMER (P1)
          </button>
          <button @click="quickAction('arret')" class="bg-gray-700 text-white p-6 rounded-xl shadow-lg font-bold active:scale-95 transition flex flex-col items-center gap-2">
            <span class="text-3xl">⏹️</span> ARRÊTER
          </button>
          <button @click="showTempModal = true" class="bg-blue-500 text-white p-6 rounded-xl shadow-lg font-bold active:scale-95 transition flex flex-col items-center gap-2">
            <span class="text-3xl">🌡️</span> RELEVÉ T°
          </button>
          <button @click="showStockModal = true" class="bg-green-600 text-white p-6 rounded-xl shadow-lg font-bold active:scale-95 transition flex flex-col items-center gap-2">
            <span class="text-3xl">📦</span> SAC VERSÉ
          </button>
        </div>
      </div>

      <!-- ============ ÉCRAN DASHBOARD ============ -->
      <div v-else class="space-y-4">
        <div v-if="loadingDashboard" class="text-center text-gray-500 py-8">Chargement...</div>
        <div v-else>
          <!-- Cards stats -->
          <div class="grid grid-cols-2 gap-3">
            <div class="bg-white p-4 rounded-xl shadow">
              <div class="text-xs text-gray-500">🔥 Marche aujourd'hui</div>
              <div class="text-2xl font-bold text-orange-600">{{ stats.duree_marche_h }}h</div>
            </div>
            <div class="bg-white p-4 rounded-xl shadow">
              <div class="text-xs text-gray-500">📊 Conso moyenne</div>
              <div class="text-2xl font-bold text-blue-600">{{ stats.kg_jour || '—' }} kg/j</div>
            </div>
            <div class="bg-white p-4 rounded-xl shadow">
              <div class="text-xs text-gray-500">🌡️ Montée T° cuisine</div>
              <div class="text-2xl font-bold text-green-600">+{{ stats.montee_temp || '—' }}°</div>
            </div>
            <div class="bg-white p-4 rounded-xl shadow">
              <div class="text-xs text-gray-500">💰 Coût du jour</div>
              <div class="text-2xl font-bold text-purple-600">{{ stats.cout_jour }} €</div>
            </div>
          </div>

          <!-- Stock -->
          <div class="bg-gradient-to-r from-green-500 to-emerald-600 text-white p-4 rounded-xl shadow">
            <div class="text-xs opacity-80">📦 STOCK RESTANT</div>
            <div class="text-3xl font-bold">{{ stats.stock_sacs }} sacs</div>
            <div class="text-sm mt-1" v-if="stats.jours_autonomie">
              ≈ {{ stats.jours_autonomie }} jours d'autonomie
            </div>
          </div>

          <!-- Graphique 7 jours -->
          <div class="bg-white p-4 rounded-xl shadow">
            <div class="text-sm font-bold mb-3">📈 7 derniers jours</div>
            <div class="space-y-2">
              <div v-for="day in history" :key="day.date" class="flex items-center gap-2">
                <div class="text-xs w-12 text-gray-500">{{ day.date.slice(5) }}</div>
                <div class="flex-1 bg-gray-100 rounded-full h-6 relative overflow-hidden">
                  <div class="bg-orange-500 h-full rounded-full flex items-center justify-end pr-2 text-xs text-white font-bold"
                       :style="{width: Math.min(100, day.duree_h * 8) + '%'}">
                    {{ day.duree_h }}h
                  </div>
                </div>
                <div class="text-xs w-20 text-right">
                  <span v-if="day.temp_ext !== null" class="text-blue-600">{{ day.temp_ext }}°</span>
                  <span class="text-gray-400 ml-1">{{ day.kwh }}kWh</span>
                </div>
              </div>
            </div>
          </div>

          <!-- Courbe EDF du jour -->
          <div class="bg-white p-4 rounded-xl shadow">
            <div class="text-sm font-bold mb-3">⚡ Courbe EDF aujourd'hui</div>
            <div v-if="edfToday.watts.length === 0" class="text-gray-400 text-sm text-center py-4">Pas de données EDF</div>
            <div v-else>
              <div class="h-32 flex items-end gap-px">
                <div v-for="(w, i) in edfToday.watts" :key="i"
                     class="flex-1 rounded-t"
                     :class="isAllumage(i) ? 'bg-orange-500' : 'bg-blue-400'"
                     :style="{height: Math.min(100, w / 20) + '%'}"
                     :title="formatTime(i) + ' : ' + w + 'W'">
                </div>
              </div>
              <div class="flex justify-between text-xs text-gray-400 mt-1">
                <span>00h</span><span>06h</span><span>12h</span><span>18h</span><span>24h</span>
              </div>
              <div class="flex gap-4 mt-2 text-xs">
                <div class="flex items-center gap-1"><span class="w-3 h-3 bg-blue-400 rounded"></span> Conso</div>
                <div class="flex items-center gap-1"><span class="w-3 h-3 bg-orange-500 rounded"></span> Allumage</div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- ============ MODAL TEMPÉRATURE ============ -->
      <div v-if="showTempModal" class="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center p-4 z-50">
        <div class="bg-white p-6 rounded-xl w-full max-w-sm">
          <h3 class="text-lg font-bold mb-4">Relevé de température</h3>
          <select v-model="tempForm.lieu" class="w-full p-3 border rounded-lg mb-3 bg-white">
            <option value="cuisine">Cuisine</option>
            <option value="salon">Salon</option>
            <option value="canape">Canapé</option>
            <option value="exterieur">Extérieur</option>
            <option value="sonde">Sonde poêle</option>
          </select>
          <input v-model.number="tempForm.temp" type="number" step="0.1" placeholder="Température (°C)" class="w-full p-3 border rounded-lg mb-3" inputmode="decimal" />
          <input v-model.number="tempForm.hum" type="number" step="1" placeholder="Humidité (%) (optionnel)" class="w-full p-3 border rounded-lg mb-4" inputmode="decimal" />
          <div class="mb-4">
            <p class="text-sm font-semibold text-gray-600 mb-2">Météo (si extérieur) :</p>
            <div class="flex gap-2 justify-around">
              <button @click="tempForm.vent = tempForm.vent ? 0 : 1" :class="tempForm.vent ? 'bg-blue-200' : 'bg-gray-100'" class="p-2 rounded-lg border text-2xl">💨</button>
              <button @click="tempForm.pluie = tempForm.pluie ? 0 : 1" :class="tempForm.pluie ? 'bg-blue-200' : 'bg-gray-100'" class="p-2 rounded-lg border text-2xl">🌧️</button>
              <button @click="tempForm.neige = tempForm.neige ? 0 : 1" :class="tempForm.neige ? 'bg-blue-200' : 'bg-gray-100'" class="p-2 rounded-lg border text-2xl">❄️</button>
            </div>
          </div>
          <div class="flex gap-2">
            <button @click="showTempModal = false" class="flex-1 bg-gray-200 p-3 rounded-lg">Annuler</button>
            <button @click="saveTemp" class="flex-1 bg-blue-600 text-white p-3 rounded-lg font-bold">Enregistrer</button>
          </div>
        </div>
      </div>

      <!-- ============ MODAL STOCK ============ -->
      <div v-if="showStockModal" class="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center p-4 z-50">
        <div class="bg-white p-6 rounded-xl w-full max-w-sm">
          <h3 class="text-lg font-bold mb-4">Sac versé</h3>
          <label class="block mb-3">
            <span class="text-sm text-gray-600">Nombre de sacs :</span>
            <input v-model.number="stockForm.nb_sacs" type="number" min="1" class="w-full p-3 border rounded-lg" />
          </label>
          <label class="block mb-4">
            <span class="text-sm text-gray-600">Niveau avant :</span>
            <select v-model="stockForm.niveau_avant" class="w-full p-3 border rounded-lg bg-white">
              <option value="vide">Vide (vis sans fin visible)</option>
              <option value="1_4">1/4 plein</option>
              <option value="moitie">Moitié</option>
              <option value="3_4">3/4 plein</option>
              <option value="plein">Plein</option>
            </select>
          </label>
          <div class="flex gap-2">
            <button @click="showStockModal = false" class="flex-1 bg-gray-200 p-3 rounded-lg">Annuler</button>
            <button @click="saveStock" class="flex-1 bg-green-600 text-white p-3 rounded-lg font-bold">Enregistrer</button>
          </div>
        </div>
      </div>

      <button @click="logout" class="w-full text-gray-500 text-sm mt-8 py-2">Déconnexion</button>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import axios from 'axios'

const token = ref(localStorage.getItem('token'))
const username = ref('admin')
const password = ref('')
const loginError = ref('')

const showTempModal = ref(false)
const showStockModal = ref(false)
const showDashboard = ref(false)
const loadingDashboard = ref(false)

const tempForm = ref({ lieu: 'cuisine', temp: '', hum: '', vent: 0, pluie: 0, neige: 0 })
const stockForm = ref({ nb_sacs: 1, niveau_avant: '1_4' })

const stats = ref(null)
const history = ref([])
const edfToday = ref({ watts: [], events: [] })

const api = axios.create({ baseURL: '/api' })
api.interceptors.request.use(config => {
  if (token.value) config.headers.Authorization = `Bearer ${token.value}`
  return config
})

const login = async () => {
  loginError.value = ''
  try {
    const res = await api.post(`/login?username=${username.value}&password=${password.value}`)
    token.value = res.data.access_token
    localStorage.setItem('token', token.value)
    password.value = ''
  } catch (e) { loginError.value = 'Identifiants incorrects' }
}

const logout = () => {
  token.value = null
  localStorage.removeItem('token')
  showDashboard.value = false
}

const quickAction = async (type, puissance = null, consigne = null) => {
  try {
    await api.post('/events', null, { params: { type, puissance, consigne } })
    alert('✅ Action enregistrée !')
  } catch (e) { alert('Erreur de connexion') }
}

const saveTemp = async () => {
  if (!tempForm.value.temp) { alert('Température requise'); return }
  try {
    await api.post('/readings', null, { params: tempForm.value })
    showTempModal.value = false
    tempForm.value = { lieu: 'cuisine', temp: '', hum: '', vent: 0, pluie: 0, neige: 0 }
    alert('✅ Température enregistrée !')
  } catch (e) { alert('Erreur de connexion') }
}

const saveStock = async () => {
  try {
    const kg = stockForm.value.nb_sacs * 15
    await api.post('/stock', null, { 
      params: { 
        action: 'versement', 
        nb_sacs: stockForm.value.nb_sacs, 
        kg: kg,
        niveau_avant: stockForm.value.niveau_avant,
        niveau_apres: 'plein'
      } 
    })
    showStockModal.value = false
    stockForm.value = { nb_sacs: 1, niveau_avant: '1_4' }
    alert('✅ Stock mis à jour !')
  } catch (e) { alert('Erreur de connexion') }
}

const openDashboard = async () => {
  showDashboard.value = true
  loadingDashboard.value = true
  try {
    const today = new Date().toISOString().slice(0, 10)
    const [s, h, e] = await Promise.all([
      api.get('/stats/today'),
      api.get('/stats/history?days=7'),
      api.get(`/edf/day?date=${today}`)
    ])
    stats.value = s.data
    history.value = h.data
    edfToday.value = e.data
  } catch (err) { 
    console.error(err)
    alert('Erreur de chargement du dashboard')
  } finally {
    loadingDashboard.value = false
  }
}

const formatTime = (i) => {
  const h = Math.floor(i / 2)
  const m = (i % 2) * 30
  return `${h}h${m.toString().padStart(2, '0')}`
}

const isAllumage = (index) => {
  return edfToday.value.events.some(e => {
    if (e.type !== 'allumage') return false
    const d = new Date(e.t)
    const slotH = Math.floor(index / 2)
    const slotM = (index % 2) * 30
    return d.getHours() === slotH && Math.floor(d.getMinutes() / 30) * 30 === slotM
  })
}
</script>
