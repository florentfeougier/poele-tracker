<template>
  <div class="min-h-screen bg-gradient-to-br from-slate-900 via-blue-900 to-slate-900 p-4">
    <!-- Login -->
    <div v-if="!token" class="max-w-md mx-auto bg-white/10 backdrop-blur-lg p-6 rounded-2xl shadow-2xl mt-20 border border-white/20">
      <h1 class="text-3xl font-bold mb-6 text-center text-white">🔥 Suivi Poêle</h1>
      <input v-model="username" placeholder="Utilisateur" class="w-full p-3 bg-white/20 border border-white/30 rounded-lg mb-3 text-white placeholder-gray-300" />
      <input v-model="password" type="password" placeholder="Mot de passe" class="w-full p-3 bg-white/20 border border-white/30 rounded-lg mb-4 text-white placeholder-gray-300" @keyup.enter="login" />
      <button @click="login" class="w-full bg-orange-500 text-white p-3 rounded-lg font-bold hover:bg-orange-600">Se connecter</button>
      <p v-if="loginError" class="text-red-300 text-sm mt-2 text-center">{{ loginError }}</p>
    </div>

    <!-- App -->
    <div v-else class="max-w-6xl mx-auto">
      <!-- Header -->
      <div class="flex justify-between items-center mb-6">
        <div>
          <h1 class="text-2xl font-bold text-white">🔥 Suivi Poêle</h1>
          <p class="text-blue-200 text-sm">Puy-Saint-André • {{ dashboard.date }}</p>
        </div>
        <div class="flex gap-2">
          <button @click="showDashboard = false"
                  :class="!showDashboard ? 'bg-orange-500 text-white' : 'bg-white/10 text-white'"
                  class="px-4 py-2 rounded-lg font-bold backdrop-blur">⚡ Saisie</button>
          <button @click="openDashboard"
                  :class="showDashboard ? 'bg-blue-500 text-white' : 'bg-white/10 text-white'"
                  class="px-4 py-2 rounded-lg font-bold backdrop-blur">📊 Dashboard</button>
          <button @click="logout" class="px-4 py-2 bg-white/10 text-white rounded-lg backdrop-blur">🚪</button>
        </div>
      </div>

      <!-- ============ SAISIE ============ -->
      <div v-if="!showDashboard" class="max-w-md mx-auto">
        <div class="grid grid-cols-2 gap-4">
          <button @click="quickAction('allumage', 'P1', 21)" class="bg-gradient-to-br from-orange-500 to-red-600 text-white p-6 rounded-2xl shadow-lg font-bold active:scale-95 transition flex flex-col items-center gap-2">
            <span class="text-4xl">🔥</span> ALLUMER (P1)
          </button>
          <button @click="quickAction('arret')" class="bg-gradient-to-br from-gray-600 to-gray-800 text-white p-6 rounded-2xl shadow-lg font-bold active:scale-95 transition flex flex-col items-center gap-2">
            <span class="text-4xl">⏹️</span> ARRÊTER
          </button>
          <button @click="showTempModal = true" class="bg-gradient-to-br from-blue-500 to-cyan-600 text-white p-6 rounded-2xl shadow-lg font-bold active:scale-95 transition flex flex-col items-center gap-2">
            <span class="text-4xl">🌡️</span> RELEVÉ T°
          </button>
          <button @click="showStockModal = true" class="bg-gradient-to-br from-green-500 to-emerald-600 text-white p-6 rounded-2xl shadow-lg font-bold active:scale-95 transition flex flex-col items-center gap-2">
            <span class="text-4xl">📦</span> SAC VERSÉ
          </button>
          <button @click="showInventoryModal = true" class="bg-gradient-to-br from-indigo-500 to-purple-600 text-white p-6 rounded-2xl shadow-lg font-bold active:scale-95 transition flex flex-col items-center gap-2 col-span-2">
            <span class="text-4xl">📋</span> INVENTAIRE STOCK
          </button>
        </div>
      </div>

      <!-- ============ DASHBOARD STYLE WEATHER APP ============ -->
      <div v-else>
        <div v-if="loading" class="text-center text-white py-20 text-xl">Chargement...</div>
        <div v-else class="grid grid-cols-1 lg:grid-cols-3 gap-6">
          
          <!-- COLONNE GAUCHE : Grande jauge T° -->
          <div class="lg:col-span-1 space-y-4">
            <div class="bg-gradient-to-br from-blue-500/30 to-cyan-500/30 backdrop-blur-lg rounded-3xl p-6 border border-white/20">
              <div class="text-center">
                <div class="text-blue-200 text-sm mb-2">Température Cuisine</div>
                <div class="relative inline-block">
                  <svg width="220" height="220" viewBox="0 0 200 200">
                    <circle cx="100" cy="100" r="80" fill="none" stroke="rgba(255,255,255,0.1)" stroke-width="12"/>
                    <circle cx="100" cy="100" r="80" fill="none" stroke="url(#grad1)" stroke-width="12"
                            stroke-dasharray="502" :stroke-dashoffset="502 - (502 * gaugeValue)"
                            stroke-linecap="round" transform="rotate(-90 100 100)"
                            style="transition: stroke-dashoffset 1s ease"/>
                    <defs>
                      <linearGradient id="grad1" x1="0%" y1="0%" x2="100%" y2="100%">
                        <stop offset="0%" style="stop-color:#f97316"/>
                        <stop offset="100%" style="stop-color:#ef4444"/>
                      </linearGradient>
                    </defs>
                  </svg>
                  <div class="absolute inset-0 flex flex-col items-center justify-center">
                    <div class="text-6xl font-bold text-white">{{ dashboard.temp_cuisine || '—' }}°</div>
                    <div class="text-blue-200 text-sm">Celsius</div>
                  </div>
                </div>
              </div>
              
              <!-- High / Low -->
              <div class="flex justify-around mt-4 pt-4 border-t border-white/20">
                <div class="text-center">
                  <div class="flex items-center gap-1 justify-center">
                    <span class="text-yellow-400">☀️</span>
                    <span class="text-2xl font-bold text-white">{{ dashboard.temp_max || '—' }}°</span>
                  </div>
                  <div class="text-blue-200 text-xs">HIGH</div>
                </div>
                <div class="text-center">
                  <div class="flex items-center gap-1 justify-center">
                    <span class="text-blue-300">🌙</span>
                    <span class="text-2xl font-bold text-white">{{ dashboard.temp_min || '—' }}°</span>
                  </div>
                  <div class="text-blue-200 text-xs">LOW</div>
                </div>
              </div>
            </div>

            <!-- T° Extérieure -->
            <div class="bg-gradient-to-br from-cyan-500/30 to-blue-500/30 backdrop-blur-lg rounded-3xl p-6 border border-white/20">
              <div class="flex items-center justify-between">
                <div>
                  <div class="text-cyan-200 text-sm">Extérieur</div>
                  <div class="text-4xl font-bold text-white">{{ dashboard.temp_ext || '—' }}°</div>
                </div>
                <div class="text-6xl">🏔️</div>
              </div>
              <div class="mt-3 text-cyan-200 text-xs">Puy-Saint-André • 1300m</div>
            </div>
          </div>

          <!-- COLONNE DROITE : Graphique + Highlights -->
          <div class="lg:col-span-2 space-y-4">
            
            <!-- Graphique 24h -->
            <div class="bg-white/10 backdrop-blur-lg rounded-3xl p-6 border border-white/20">
              <div class="flex justify-between items-center mb-4">
                <h3 class="text-white font-bold text-lg">📊 Aujourd'hui</h3>
                <div class="flex gap-2">
                  <button @click="chartMode = 'temp'" :class="chartMode === 'temp' ? 'bg-blue-500' : 'bg-white/10'" class="px-3 py-1 rounded-lg text-white text-sm">T°</button>
                  <button @click="chartMode = 'edf'" :class="chartMode === 'edf' ? 'bg-yellow-500' : 'bg-white/10'" class="px-3 py-1 rounded-lg text-white text-sm">EDF</button>
                </div>
              </div>
              
              <div v-if="chartMode === 'temp'" class="h-48 flex items-end gap-1">
                <div v-for="(t, i) in hourlyTemp" :key="i" class="flex-1 flex flex-col items-center justify-end">
                  <div class="bg-gradient-to-t from-blue-500 to-cyan-400 rounded-t w-full"
                       :style="{height: Math.max(10, ((t - 0) / 25) * 100) + '%'}"
                       :title="formatHour(i) + ' : ' + t + '°'"></div>
                  <div class="text-white/60 text-xs mt-1">{{ formatHour(i) }}</div>
                </div>
              </div>
              
              <div v-else class="h-48 flex items-end gap-1">
                <div v-for="(w, i) in hourlyEdf" :key="i" class="flex-1 flex flex-col items-center justify-end">
                  <div class="bg-gradient-to-t from-yellow-500 to-orange-400 rounded-t w-full"
                       :style="{height: Math.min(100, (w / 3000) * 100) + '%'}"
                       :title="formatHour(i) + ' : ' + w + 'W'"></div>
                  <div class="text-white/60 text-xs mt-1">{{ formatHour(i) }}</div>
                </div>
              </div>
            </div>

            <!-- HIGHLIGHTS -->
            <div class="grid grid-cols-2 md:grid-cols-3 gap-4">
              
              <!-- Durée de marche -->
              <div class="bg-white/10 backdrop-blur-lg rounded-2xl p-4 border border-white/20">
                <div class="text-blue-200 text-xs mb-2">🔥 DURÉE DE MARCHE</div>
                <div class="flex items-end gap-2">
                  <div class="text-3xl font-bold text-white">{{ dashboard.duree_marche_h }}</div>
                  <div class="text-blue-200 text-sm mb-1">heures</div>
                </div>
                <div class="mt-2 bg-white/10 rounded-full h-2">
                  <div class="bg-gradient-to-r from-orange-500 to-red-500 h-2 rounded-full"
                       :style="{width: Math.min(100, (dashboard.duree_marche_h / 24) * 100) + '%'}"></div>
                </div>
              </div>

              <!-- Stock -->
              <div class="bg-white/10 backdrop-blur-lg rounded-2xl p-4 border border-white/20">
                <div class="text-green-200 text-xs mb-2">📦 STOCK RESTANT</div>
                <div class="flex items-end gap-2">
                  <div class="text-3xl font-bold text-white">{{ dashboard.stock_sacs }}</div>
                  <div class="text-green-200 text-sm mb-1">sacs</div>
                </div>
                <div class="mt-2 bg-white/10 rounded-full h-2">
                  <div class="bg-gradient-to-r from-green-500 to-emerald-500 h-2 rounded-full"
                       :style="{width: Math.min(100, (dashboard.stock_sacs / 20) * 100) + '%'}"></div>
                </div>
              </div>

              <!-- Conso kg/j -->
              <div class="bg-white/10 backdrop-blur-lg rounded-2xl p-4 border border-white/20">
                <div class="text-orange-200 text-xs mb-2">📊 CONSO MOYENNE</div>
                <div class="flex items-end gap-2">
                  <div class="text-3xl font-bold text-white">{{ dashboard.kg_jour || '—' }}</div>
                  <div class="text-orange-200 text-sm mb-1">kg/j</div>
                </div>
                <div class="text-orange-200/60 text-xs mt-2">≈ {{ dashboard.kg_jour ? (dashboard.kg_jour / 15).toFixed(1) : '—' }} sac/j</div>
              </div>

              <!-- Coût -->
              <div class="bg-white/10 backdrop-blur-lg rounded-2xl p-4 border border-white/20">
                <div class="text-purple-200 text-xs mb-2">💰 COÛT DU JOUR</div>
                <div class="flex items-end gap-2">
                  <div class="text-3xl font-bold text-white">{{ dashboard.cout_jour }}</div>
                  <div class="text-purple-200 text-sm mb-1">€</div>
                </div>
                <div class="text-purple-200/60 text-xs mt-2">≈ {{ (dashboard.cout_jour * 30).toFixed(0) }} €/mois</div>
              </div>

              <!-- kWh EDF -->
              <div class="bg-white/10 backdrop-blur-lg rounded-2xl p-4 border border-white/20">
                <div class="text-yellow-200 text-xs mb-2">⚡ CONSO EDF</div>
                <div class="flex items-end gap-2">
                  <div class="text-3xl font-bold text-white">{{ dashboard.kwh }}</div>
                  <div class="text-yellow-200 text-sm mb-1">kWh</div>
                </div>
                <div class="text-yellow-200/60 text-xs mt-2">Aujourd'hui</div>
              </div>

              <!-- Lever/Coucher soleil -->
              <div class="bg-white/10 backdrop-blur-lg rounded-2xl p-4 border border-white/20">
                <div class="text-amber-200 text-xs mb-2">🌅 SOLEIL</div>
                <div class="flex justify-between items-center">
                  <div>
                    <div class="flex items-center gap-1">
                      <span class="text-yellow-400">↑</span>
                      <span class="text-xl font-bold text-white">{{ dashboard.sunrise }}</span>
                    </div>
                  </div>
                  <div>
                    <div class="flex items-center gap-1">
                      <span class="text-orange-400">↓</span>
                      <span class="text-xl font-bold text-white">{{ dashboard.sunset }}</span>
                    </div>
                  </div>
                </div>
              </div>

            </div>
          </div>
        </div>
      </div>

      <!-- ============ MODALS ============ -->
      <div v-if="showTempModal" class="fixed inset-0 bg-black/70 backdrop-blur-sm flex items-center justify-center p-4 z-50">
        <div class="bg-white rounded-2xl p-6 w-full max-w-sm">
          <h3 class="text-lg font-bold mb-4">🌡️ Relevé de température</h3>
          <select v-model="tempForm.lieu" class="w-full p-3 border rounded-lg mb-3">
            <option value="cuisine">Cuisine</option>
            <option value="salon">Salon</option>
            <option value="canape">Canapé</option>
            <option value="exterieur">Extérieur</option>
            <option value="sonde">Sonde poêle</option>
          </select>
          <input v-model.number="tempForm.temp" type="number" step="0.1" placeholder="Température (°C)" class="w-full p-3 border rounded-lg mb-3" />
          <div class="flex gap-2">
            <button @click="showTempModal = false" class="flex-1 bg-gray-200 p-3 rounded-lg">Annuler</button>
            <button @click="saveTemp" class="flex-1 bg-blue-600 text-white p-3 rounded-lg font-bold">Enregistrer</button>
          </div>
        </div>
      </div>

      <div v-if="showStockModal" class="fixed inset-0 bg-black/70 backdrop-blur-sm flex items-center justify-center p-4 z-50">
        <div class="bg-white rounded-2xl p-6 w-full max-w-sm">
          <h3 class="text-lg font-bold mb-4">📦 Sac versé</h3>
          <input v-model.number="stockForm.nb_sacs" type="number" min="1" class="w-full p-3 border rounded-lg mb-3" placeholder="Nombre de sacs" />
          <div class="flex gap-2">
            <button @click="showStockModal = false" class="flex-1 bg-gray-200 p-3 rounded-lg">Annuler</button>
            <button @click="saveStock" class="flex-1 bg-green-600 text-white p-3 rounded-lg font-bold">Enregistrer</button>
          </div>
        </div>
      </div>

      <div v-if="showInventoryModal" class="fixed inset-0 bg-black/70 backdrop-blur-sm flex items-center justify-center p-4 z-50">
        <div class="bg-white rounded-2xl p-6 w-full max-w-sm">
          <h3 class="text-lg font-bold mb-2">📋 Inventaire</h3>
          <p class="text-sm text-gray-600 mb-4">Nombre de sacs entiers dans le placard :</p>
          <input v-model.number="inventoryForm.nb_sacs" type="number" min="0" class="w-full p-3 border rounded-lg text-2xl font-bold text-center mb-4" />
          <div class="flex gap-2">
            <button @click="showInventoryModal = false" class="flex-1 bg-gray-200 p-3 rounded-lg">Annuler</button>
            <button @click="saveInventory" class="flex-1 bg-indigo-600 text-white p-3 rounded-lg font-bold">Valider</button>
          </div>
        </div>
      </div>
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
const showInventoryModal = ref(false)
const showDashboard = ref(false)
const loading = ref(false)
const chartMode = ref('temp')

const tempForm = ref({ lieu: 'cuisine', temp: '', hum: 0 })
const stockForm = ref({ nb_sacs: 1 })
const inventoryForm = ref({ nb_sacs: 0 })

const dashboard = ref({
  temp_cuisine: null, temp_ext: null, temp_min: null, temp_max: null,
  duree_marche_h: 0, stock_sacs: 0, kg_jour: null, cout_jour: 0, kwh: 0,
  sunrise: '08:05', sunset: '17:00', date: '', humidite: null
})

const hourlyTemp = ref(Array(24).fill(0))
const hourlyEdf = ref(Array(48).fill(0))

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
    tempForm.value = { lieu: 'cuisine', temp: '', hum: 0 }
    alert('✅ Température enregistrée !')
    if (showDashboard.value) openDashboard()
  } catch (e) { alert('Erreur de connexion') }
}

const saveStock = async () => {
  try {
    await api.post('/stock', null, { params: { action: 'versement', nb_sacs: stockForm.value.nb_sacs, kg: stockForm.value.nb_sacs * 15 } })
    showStockModal.value = false
    stockForm.value = { nb_sacs: 1 }
    alert('✅ Stock mis à jour !')
    if (showDashboard.value) openDashboard()
  } catch (e) { alert('Erreur de connexion') }
}

const saveInventory = async () => {
  try {
    await api.post('/inventory', null, { params: { nb_sacs: inventoryForm.value.nb_sacs } })
    showInventoryModal.value = false
    inventoryForm.value = { nb_sacs: 0 }
    alert('✅ Inventaire enregistré !')
    if (showDashboard.value) openDashboard()
  } catch (e) { alert('Erreur de connexion') }
}

const openDashboard = async () => {
  showDashboard.value = true
  loading.value = true
  try {
    const today = new Date().toISOString().slice(0, 10)
    const [d, h, e] = await Promise.all([
      api.get('/stats/dashboard'),
      api.get('/stats/history?days=1'),
      api.get(`/edf/day?date=${today}`)
    ])
    dashboard.value = d.data
    
    // Données EDF pour graphique
    if (e.data.watts && e.data.watts.length > 0) {
      hourlyEdf.value = e.data.watts
    }
    
    // Températures horaires (on utilise l'historique du jour)
    // On récupère les readings du jour pour cuisine
    const readingsRes = await api.get(`/readings/today?lieu=cuisine`)
    if (readingsRes.data && readingsRes.data.length > 0) {
      const byHour = {}
      readingsRes.data.forEach(r => {
        const hour = new Date(r.t).getHours()
        byHour[hour] = r.temp
      })
      hourlyTemp.value = Array(24).fill(0).map((_, i) => byHour[i] || 0)
    }
  } catch (err) {
    console.error(err)
    alert('Erreur de chargement')
  } finally {
    loading.value = false
  }
}

const formatHour = (i) => {
  if (chartMode.value === 'edf') {
    const h = Math.floor(i / 2)
    return `${h}h`
  }
  return `${i}h`
}

const gaugeValue = ref(0.7) // sera calculé dynamiquement
</script>
