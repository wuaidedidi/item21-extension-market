<template>
  <div class="stat-card">
    <div class="icon" :class="tone">
      <component :is="icon" />
    </div>
    <div>
      <p>{{ label }}</p>
      <strong>{{ value }}</strong>
      <span v-if="hint">{{ hint }}</span>
    </div>
  </div>
</template>

<script setup>
defineProps({
  label: String,
  value: [String, Number],
  hint: String,
  icon: { type: String, default: 'DataLine' },
  tone: { type: String, default: 'teal' }
})
</script>

<style scoped>
.stat-card {
  display: flex;
  align-items: center;
  gap: 14px;
  min-height: 108px;
  padding: 18px;
  background: linear-gradient(180deg, #ffffff, #f8fbfb);
  border: 1px solid var(--line);
  border-radius: 8px;
  box-shadow: 0 12px 28px rgba(29, 58, 66, 0.08);
}

.icon {
  width: 44px;
  height: 44px;
  display: grid;
  place-items: center;
  border-radius: 8px;
  color: #fff;
}

.icon :deep(svg) {
  width: 22px;
  height: 22px;
}

.teal {
  background: #117d86;
}

.green {
  background: #2f9d67;
}

.amber {
  background: #d8902f;
}

.ink {
  background: #243845;
}

p {
  margin: 0 0 8px;
  color: var(--muted);
  font-size: 13px;
}

strong {
  display: block;
  font-size: 28px;
  line-height: 1;
}

span {
  display: block;
  margin-top: 8px;
  color: var(--muted);
  font-size: 12px;
}
</style>
