<template>
  <div v-if="show" @click.self="$emit('close')" class="avatar-modal-overlay">
    <div class="avatar-modal">
      <div class="avatar-header">
        <h3>选择头像</h3>
        <button @click="$emit('close')" class="close-btn">×</button>
      </div>
      <div class="avatar-grid">
        <div
          v-for="avatar in AVATAR_LIST"
          :key="avatar.id"
          @click="$emit('select', avatar)"
          :class="['avatar-item', { selected: avatar.id === currentAvatar }]"
          :title="avatar.name"
        >
          {{ avatar.emoji }}
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { AVATAR_LIST } from '@/data/avatars'

defineProps({
  show: Boolean,
  currentAvatar: String
})

defineEmits(['close', 'select'])
</script>

<style scoped>
.avatar-modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background: rgba(0, 0, 0, 0.8);
  backdrop-filter: blur(5px);
  z-index: 2000;
  display: flex;
  align-items: center;
  justify-content: center;
  animation: fadeIn 0.2s ease;
}

.avatar-modal {
  background: rgba(10, 20, 40, 0.95);
  border: 1px solid rgba(0, 255, 255, 0.3);
  border-radius: 12px;
  box-shadow: 0 0 30px rgba(0, 255, 255, 0.3);
  min-width: 400px;
  max-width: 90%;
  max-height: 80vh;
  overflow-y: auto;
  animation: slideIn 0.3s ease;
}

.avatar-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px;
  border-bottom: 1px solid rgba(0, 255, 255, 0.2);
}

.avatar-header h3 {
  margin: 0;
  font-size: 18px;
  font-weight: 600;
  color: #00ffff;
  text-shadow: 0 0 10px rgba(0, 255, 255, 0.5);
}

.close-btn {
  background: none;
  border: none;
  color: rgba(0, 255, 255, 0.6);
  font-size: 28px;
  cursor: pointer;
  padding: 0;
  transition: all 0.2s ease;
}

.close-btn:hover {
  color: #00ffff;
}

.avatar-grid {
  display: grid;
  grid-template-columns: repeat(5, 1fr);
  gap: 16px;
  padding: 20px;
}

.avatar-item {
  aspect-ratio: 1;
  background: rgba(0, 20, 40, 0.8);
  border: 2px solid rgba(0, 255, 255, 0.3);
  border-radius: 12px;
  cursor: pointer;
  transition: all 0.3s ease;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 32px;
}

.avatar-item:hover {
  transform: scale(1.1) rotate(5deg);
  box-shadow: 0 0 20px rgba(0, 255, 255, 0.6);
  border-color: #00ffff;
  z-index: 1;
}

.avatar-item.selected {
  border-color: #00ff88;
  box-shadow: 0 0 25px rgba(0, 255, 136, 0.8);
  background: rgba(0, 255, 136, 0.15);
  transform: scale(1.05);
}

/* Scrollbar styling */
.avatar-modal::-webkit-scrollbar {
  width: 8px;
}

.avatar-modal::-webkit-scrollbar-track {
  background: rgba(0, 20, 40, 0.5);
  border-radius: 4px;
}

.avatar-modal::-webkit-scrollbar-thumb {
  background: rgba(0, 255, 255, 0.3);
  border-radius: 4px;
}

.avatar-modal::-webkit-scrollbar-thumb:hover {
  background: rgba(0, 255, 255, 0.5);
}

@keyframes fadeIn {
  from { opacity: 0; }
  to { opacity: 1; }
}

@keyframes slideIn {
  from {
    transform: scale(0.9);
    opacity: 0;
  }
  to {
    transform: scale(1);
    opacity: 1;
  }
}
</style>
