<template>
  <svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
    <path v-for="(path, index) in (paths[name] || paths.chat)" :key="index" :d="path" />
  </svg>
</template>
<script setup>
defineProps({ name: { type: String, default: 'chat' } })
const paths = {
  plus: ['M12 5v14M5 12h14'],
  compose: ['M16 3h5v5M21 3 11 13M19 13v6H5V5h6'],
  panel: ['M3 4h18v16H3zM15 4v16'],
  chat: ['M21 11.5a8.4 8.4 0 0 1-.9 3.8 8.5 8.5 0 0 1-7.6 4.7 8.4 8.4 0 0 1-3.8-.9L3 21l1.9-5.7a8.4 8.4 0 0 1-.9-3.8 8.5 8.5 0 0 1 4.7-7.6 8.4 8.4 0 0 1 3.8-.9h.5a8.5 8.5 0 0 1 8 8z'],
  book: ['M12 5v16M12 5C9 3 5 3 2 4v16c3-1 7-1 10 1 3-2 7-2 10-1V4c-3-1-7-1-10 1'],
  chart: ['M4 20V10h4v10M10 20V4h4v16M16 20v-7h4v7'],
  settings: ['M10 2h4l.8 2.6 2 .9 2.5-1.1 2.2 3.7-2 2v3.8l2 2-2.2 3.7-2.5-1.1-2 .9L14 22h-4l-.8-2.6-2-.9-2.5 1.1-2.2-3.7 2-2v-3.8l-2-2 2.2-3.7 2.5 1.1 2-.9z','M15.5 12A3.5 3.5 0 1 1 8.5 12a3.5 3.5 0 0 1 7 0'],
  grid: ['M3 4.5A1.5 1.5 0 0 1 4.5 3h4A1.5 1.5 0 0 1 10 4.5v4A1.5 1.5 0 0 1 8.5 10h-4A1.5 1.5 0 0 1 3 8.5zM14 4.5A1.5 1.5 0 0 1 15.5 3h4A1.5 1.5 0 0 1 21 4.5v4a1.5 1.5 0 0 1-1.5 1.5h-4A1.5 1.5 0 0 1 14 8.5zM3 15.5A1.5 1.5 0 0 1 4.5 14h4a1.5 1.5 0 0 1 1.5 1.5v4A1.5 1.5 0 0 1 8.5 21h-4A1.5 1.5 0 0 1 3 19.5zM14 15.5a1.5 1.5 0 0 1 1.5-1.5h4a1.5 1.5 0 0 1 1.5 1.5v4a1.5 1.5 0 0 1-1.5 1.5h-4a1.5 1.5 0 0 1-1.5-1.5z'],
  activity: ['M2 12h5l3-9 4 18 3-9h5'],
  headset: ['M3 15v-3a9 9 0 0 1 18 0v4q0 5-5 5h-3M3 12h4v6H5q-2 0-2-2zM21 12h-4v6h3'],
  plane: ['M21 3 3 10l7.7 3.4L14 21zM10.7 13.4 21 3'],
  history: ['M3 11a9 9 0 1 1 2 7M3 5v6h6M12 7v5l3 2'],
  spark: ['M10 3c1.2 6.6 2.4 8 9 9.4-6.6 1.2-7.8 2.6-9 9.2C8.7 15 7.4 13.6 1 12.4 7.4 11 8.7 9.6 10 3ZM19 2v6m-3-3h6'],
  user: ['M16 8a4 4 0 1 1-8 0 4 4 0 0 1 8 0ZM4 21a8 7 0 0 1 16 0'],
  help: ['M21.4 12a9.4 9.4 0 1 1-18.8 0 9.4 9.4 0 1 1 18.8 0M9.4 9a2.7 2.7 0 0 1 5.3.4c0 2.2-2.7 2.4-2.7 4M12 17v.1'],
  sidebar: ['M5 4h14q2 0 2 2v12q0 2-2 2H5q-2 0-2-2V6q0-2 2-2ZM9 4v16'],
  sliders: ['M4 7h7m4 0h5M4 17h3m4 0h9M11 4v6M7 14v6'],
  document: ['M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8zM14 2v6h6M8 13h8M8 17h6'],
  trash: ['M3 6h18M9 6V3h6v3M5 6l1 15h12l1-15M10 10v7M14 10v7'],
  arrow: ['M12 19V5M5 12l7-7 7 7'],
  northeast: ['M7 17 17 7M7 7h10v10'],
  chevron: ['M9 5l7 7-7 7'],
  close: ['M6 6l12 12M18 6 6 18'],
  refresh: ['M20 7v5h-5M4 17v-5h5M6.1 6.1A8 8 0 0 1 20 12M4 12a8 8 0 0 0 13.9 5.9'],
  check: ['M5 12l4 4L19 6'],
  route: ['M6 8v8M18 8v3a3 3 0 0 1-3 3H9', 'M9 5a3 3 0 1 1-6 0 3 3 0 0 1 6 0M9 19a3 3 0 1 1-6 0 3 3 0 0 1 6 0M21 5a3 3 0 1 1-6 0 3 3 0 0 1 6 0'],
  search: ['M19 19l-5-5M16 9a7 7 0 1 1-14 0 7 7 0 0 1 14 0'],
  upload: ['M12 16V3M7 8l5-5 5 5M4 15v5h16v-5'],
  play: ['m8 4 12 8-12 8z'],
  copy: ['M9 9h12v12H9zM15 5V3H3v12h2'],
  alert: ['M12 3 2 21h20zM12 9v5M12 17v.1'],
  menu: ['M4 6h16M4 12h16M4 18h16']
}
</script>
