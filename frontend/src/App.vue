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
              <div class
