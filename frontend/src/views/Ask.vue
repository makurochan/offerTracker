<script setup>
import AskAiCard from '../components/AskAiCard.vue'

// 询问 AI: questions about the whole job hunt (every company at once); the conversation fills the page
</script>

<template>
  <div class="page">
    <AskAiCard class="full" />
  </div>
</template>

<style scoped>
.full { height: max(480px, calc(100vh - 76px)); }

@media (max-width: 760px) {
  .full { height: max(480px, calc(100vh - 180px)); }
}
</style>
