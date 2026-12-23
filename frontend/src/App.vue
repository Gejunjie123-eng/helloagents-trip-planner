<template>
  <div id="app">
    <a-layout style="min-height: 100vh">
      <a-layout-header class="app-header">
        <div class="app-logo">🌍 HelloAgents智能旅行助手</div>
        <nav class="app-nav">
          <router-link to="/" class="nav-link">行程规划</router-link>
          <router-link to="/tools" class="nav-link">出行工具</router-link>
        </nav>
      </a-layout-header>
      <a-layout-content style="padding: 24px">
        <router-view />
      </a-layout-content>
      <a-layout-footer style="text-align: center">
        HelloAgents智能旅行助手 ©2025 基于HelloAgents框架
      </a-layout-footer>
    </a-layout>
  </div>
</template>

<script setup lang="ts">
</script>

<style>
#app {
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial,
    'Noto Sans', sans-serif;
}

.app-header {
  background: #001529;
  padding: 0 50px;
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.app-logo {
  color: #fff;
  font-size: 24px;
  font-weight: bold;
  white-space: nowrap;
}

.app-nav {
  display: flex;
  align-items: center;
  gap: 8px;
}

.nav-link {
  color: rgba(255, 255, 255, 0.7);
  font-size: 15px;
  padding: 6px 14px;
  border-radius: 6px;
  transition: all 0.2s;
}

.nav-link:hover {
  color: #fff;
  background: rgba(255, 255, 255, 0.12);
}

.nav-link.router-link-exact-active {
  color: #fff;
  background: rgba(24, 144, 255, 0.35);
}

@media (max-width: 768px) {
  .app-header {
    padding: 0 16px;
  }

  .app-logo {
    font-size: 17px;
  }

  .nav-link {
    font-size: 14px;
    padding: 6px 8px;
  }
}
</style>

