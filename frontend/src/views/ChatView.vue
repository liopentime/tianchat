<template>
    <div style="font-family: 'Orbitron', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; background: #0a0a1a; height: 100vh; overflow: hidden; position: relative;">
        <!-- 粒子背景 -->
        <div id="particles-chat" style="position: fixed; top: 0; left: 0; width: 100%; height: 100%; z-index: 0; pointer-events: none;"></div>

        <!-- 扫描线效果 -->
        <div style="position: fixed; top: 0; left: 0; width: 100%; height: 100%; background: repeating-linear-gradient(0deg, rgba(0, 255, 255, 0.03) 0px, rgba(0, 255, 255, 0.03) 1px, transparent 1px, transparent 2px); z-index: 1; pointer-events: none;"></div>

        <!-- 网格背景 -->
        <div style="position: fixed; top: 0; left: 0; width: 100%; height: 100%; background-image: linear-gradient(rgba(0, 255, 255, 0.1) 1px, transparent 1px), linear-gradient(90deg, rgba(0, 255, 255, 0.1) 1px, transparent 1px); background-size: 50px 50px; z-index: 0; animation: gridMove 20s linear infinite;"></div>

        <div v-if="loading" style="display: flex; align-items: center; justify-content: center; height: 100vh; flex-direction: column; gap: 20px; position: relative; z-index: 10;">
            <div style="width: 50px; height: 50px; border: 4px solid rgba(0, 255, 255, 0.3); border-top-color: #00ffff; border-radius: 50%; animation: spin 1s linear infinite;"></div>
            <p style="color: #00ffff;">正在加载...</p>
        </div>
        <div v-else style="display: flex; height: 100vh; position: relative; z-index: 10;">
            <!-- 侧边栏 -->
            <div style="width: 280px; background: rgba(10, 20, 40, 0.85); border-right: 1px solid rgba(0, 255, 255, 0.2); display: flex; flex-direction: column; backdrop-filter: blur(10px);">
                <div style="padding: 20px; border-bottom: 1px solid rgba(0, 255, 255, 0.2); display: flex; justify-content: space-between; align-items: center;">
                    <span style="font-size: 18px; font-weight: 600; color: #00ffff; text-shadow: 0 0 5px rgba(0, 255, 255, 0.5); letter-spacing: 1px;">TianChat</span>
                    <button @click="goBack" :style="{ padding: '8px 16px', background: 'rgba(0, 255, 255, 0.1)', color: '#00ffff', border: '1px solid rgba(0, 255, 255, 0.3)', borderRadius: 6, fontWeight: 500, cursor: 'pointer', transition: 'all 0.3s ease', textTransform: 'uppercase', letterSpacing: '1px' }">返回</button>
                </div>

                <!-- 用户信息 -->
                <div style="padding: 15px 20px; border-bottom: 1px solid rgba(0, 255, 255, 0.2); background: rgba(0, 20, 40, 0.6);">
                    <div style="display: flex; align-items: center; gap: 12px;">
                        <div
                            @click="showAvatarPicker = true"
                            :style="{
                                width: 40, height: 40,
                                borderRadius: '50%',
                                display: 'flex', alignItems: 'center', justifyContent: 'center',
                                boxShadow: '0 0 10px rgba(0, 255, 255, 0.5)',
                                cursor: 'pointer',
                                transition: 'all 0.3s ease',
                                overflow: 'hidden',
                                background: getCurrentUserAvatar() ? 'rgba(0, 20, 40, 0.8)' : 'linear-gradient(135deg, #00ffff 0%, #0080ff 100%)'
                            }"
                            title="点击更换头像"
                        >
                            <span v-if="getCurrentUserAvatar()" :style="{ fontSize: 24 }">
                                {{ getCurrentUserAvatar() }}
                            </span>
                            <span v-else :style="{ color: '#0a0a1a', fontSize: 16, fontWeight: 600 }">
                                {{ currentUser?.username?.charAt(0).toUpperCase() }}
                            </span>
                        </div>
                        <div>
                            <div :style="{ fontWeight: 600, color: '#00ffff', textShadow: '0 0 5px rgba(0, 255, 255, 0.5)' }">{{ currentUser?.username }}</div>
                            <div :style="{ fontSize: 12, color: '#00ff88', textShadow: '0 0 5px rgba(0, 255, 136, 0.5)' }">在线</div>
                        </div>
                    </div>
                </div>

                <!-- 房间列表头部 -->
                <div style="padding: 15px 20px 10px;">
                    <div :style="{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 12 }">
                        <span :style="{ fontSize: 12, fontWeight: 600, color: 'rgba(0, 255, 255, 0.6)', textTransform: 'uppercase', letterSpacing: '1px' }">房间</span>
                        <button @click="showCreateRoomModal = true" :style="{ width: 32, height: 32, background: 'linear-gradient(135deg, #00ffff 0%, #0080ff 100%)', border: 'none', borderRadius: 6, color: '#0a0a1a', fontSize: 20, fontWeight: 600, cursor: 'pointer', transition: 'all 0.3s ease', display: 'flex', alignItems: 'center', justifyContent: 'center', boxShadow: '0 0 10px rgba(0, 255, 255, 0.5)' }" title="创建房间">
                            ➕
                        </button>
                    </div>

                    <!-- 搜索框 -->
                    <div :style="{ position: 'relative' }">
                        <input
                            v-model="searchQuery"
                            type="text"
                            placeholder="搜索房间..."
                            :style="{ width: '100%', padding: '10px 36px 10px 12px', background: 'rgba(0, 20, 40, 0.8)', border: '1px solid rgba(0, 255, 255, 0.3)', borderRadius: 6, fontSize: 13, outline: 'none', transition: 'all 0.3s ease', color: '#ffffff' }"
                            @focus="$event.target.style.borderColor = 'rgba(0, 255, 255, 0.6)'"
                            @blur="$event.target.style.borderColor = 'rgba(0, 255, 255, 0.3)'"
                        />
                        <div v-if="isSearching" :style="{ position: 'absolute', right: 12, top: '50%', transform: 'translateY(-50%)', width: 16, height: 16, border: '2px solid rgba(0, 255, 255, 0.3)', borderTopColor: '#00ffff', borderRadius: '50%', animation: 'spin 1s linear infinite' }"></div>
                        <button
                            v-else-if="searchQuery"
                            @click="searchQuery = ''; loadRooms()"
                            :style="{ position: 'absolute', right: 12, top: '50%', transform: 'translateY(-50%)', background: 'none', border: 'none', color: 'rgba(0, 255, 255, 0.6)', cursor: 'pointer', fontSize: 16, padding: 0, transition: 'all 0.2s ease' }"
                            @mouseover="$event.target.style.color = '#00ffff'"
                            @mouseout="$event.target.style.color = 'rgba(0, 255, 255, 0.6)'"
                        >✕</button>
                    </div>
                </div>

                <div style="flex: 1; overflow-y: auto;">
                    <!-- Loading state -->
                    <div v-if="isSearching" :style="{ padding: '40px 20px', textAlign: 'center', color: 'rgba(0, 255, 255, 0.6)' }">
                        <div :style="{ width: 40, height: 40, margin: '0 auto 16px', border: '3px solid rgba(0, 255, 255, 0.3)', borderTopColor: '#00ffff', borderRadius: '50%', animation: 'spin 1s linear infinite' }"></div>
                        <div :style="{ fontSize: 14 }">搜索中...</div>
                    </div>

                    <!-- Empty state -->
                    <div v-else-if="!isSearching && globalLobbies.length === 0 && myCreatedLobbies.length === 0 && searchQuery"
                         :style="{ padding: '40px 20px', textAlign: 'center', color: 'rgba(0, 255, 255, 0.5)' }">
                        <div :style="{ fontSize: 48, marginBottom: 12 }">🔍</div>
                        <div :style="{ fontSize: 14, marginBottom: 4 }">未找到匹配的房间</div>
                        <div :style="{ fontSize: 12 }">尝试其他关键词或创建新房间</div>
                    </div>

                    <!-- 全局大厅部分 -->
                    <div v-if="globalLobbies.length > 0">
                        <div @click="toggleGlobalSection"
                             :style="{ padding: '12px 20px', cursor: 'pointer', display: 'flex', alignItems: 'center', justifyContent: 'space-between', background: 'rgba(0, 20, 40, 0.6)', borderBottom: '1px solid rgba(0, 255, 255, 0.1)' }">
                            <span :style="{ fontSize: 13, fontWeight: 600, color: 'rgba(0, 255, 255, 0.8)', textTransform: 'uppercase', letterSpacing: '1px' }">
                                🌐 全局大厅 ({{ globalLobbies.length }})
                            </span>
                            <span :style="{ fontSize: 16, color: 'rgba(0, 255, 255, 0.6)', transition: 'transform 0.3s ease', transform: globalExpanded ? 'rotate(180deg)' : 'rotate(0deg)' }">▼</span>
                        </div>

                        <div v-show="globalExpanded">
                            <div v-for="room in globalLobbies"
                                 :key="room.id"
                                 @click="switchRoom(room.id)"
                                 :style="{ padding: '12px 20px', cursor: 'pointer', display: 'flex', alignItems: 'center', gap: 12, transition: 'all 0.3s ease', background: currentRoomId === room.id ? 'rgba(0, 255, 255, 0.2)' : 'transparent', borderLeft: currentRoomId === room.id ? '3px solid #00ffff' : '3px solid transparent' }">
                                <div :style="{ width: 36, height: 36, background: 'linear-gradient(135deg, #00ffff 0%, #0080ff 100%)', borderRadius: 8, display: 'flex', alignItems: 'center', justifyContent: 'center', color: '#0a0a1a', fontSize: 18, boxShadow: currentRoomId === room.id ? '0 0 15px rgba(0, 255, 255, 0.5)' : 'none' }">#</div>
                                <div style="flex: 1;">
                                    <div :style="{ fontWeight: 500, color: currentRoomId === room.id ? '#00ffff' : 'rgba(0, 255, 255, 0.8)', textShadow: currentRoomId === room.id ? '0 0 5px rgba(0, 255, 255, 0.5)' : 'none' }">{{ room.name }}</div>
                                    <div :style="{ fontSize: 12, color: 'rgba(0, 255, 255, 0.5)' }">{{ room.users }} 位在线用户</div>
                                </div>
                            </div>
                        </div>
                    </div>

                    <!-- 我创建的大厅部分 -->
                    <div v-if="myCreatedLobbies.length > 0">
                        <div @click="toggleMyCreatedSection"
                             :style="{ padding: '12px 20px', cursor: 'pointer', display: 'flex', alignItems: 'center', justifyContent: 'space-between', background: 'rgba(0, 20, 40, 0.6)', borderBottom: '1px solid rgba(0, 255, 255, 0.1)' }">
                            <span :style="{ fontSize: 13, fontWeight: 600, color: 'rgba(0, 255, 255, 0.8)', textTransform: 'uppercase', letterSpacing: '1px' }">
                                👑 我创建的大厅 ({{ myCreatedLobbies.length }})
                            </span>
                            <span :style="{ fontSize: 16, color: 'rgba(0, 255, 255, 0.6)', transition: 'transform 0.3s ease', transform: myCreatedExpanded ? 'rotate(180deg)' : 'rotate(0deg)' }">▼</span>
                        </div>

                        <div v-show="myCreatedExpanded">
                            <div v-for="room in myCreatedLobbies"
                                 :key="room.id"
                                 @click="switchRoom(room.id)"
                                 :style="{ padding: '12px 20px', cursor: 'pointer', display: 'flex', alignItems: 'center', gap: 12, transition: 'all 0.3s ease', background: currentRoomId === room.id ? 'rgba(0, 255, 255, 0.2)' : 'transparent', borderLeft: currentRoomId === room.id ? '3px solid #00ffff' : '3px solid transparent' }">
                                <div :style="{ width: 36, height: 36, background: 'linear-gradient(135deg, #ffd700 0%, #ff8c00 100%)', borderRadius: 8, display: 'flex', alignItems: 'center', justifyContent: 'center', color: '#0a0a1a', fontSize: 18, boxShadow: currentRoomId === room.id ? '0 0 15px rgba(255, 215, 0, 0.5)' : 'none' }">👑</div>
                                <div style="flex: 1;">
                                    <div :style="{ fontWeight: 500, color: currentRoomId === room.id ? '#ffd700' : 'rgba(255, 215, 0, 0.8)', textShadow: currentRoomId === room.id ? '0 0 5px rgba(255, 215, 0, 0.5)' : 'none' }">{{ room.name }}</div>
                                    <div :style="{ fontSize: 12, color: 'rgba(0, 255, 255, 0.5)' }">{{ room.users }} 位在线用户</div>
                                </div>
                            </div>
                        </div>
                    </div>
                </div>

                <div style="padding: 15px 20px; border-top: 1px solid rgba(0, 255, 255, 0.2);">
                    <button @click="handleLogout" :style="{ width: '100%', padding: '10px', background: 'rgba(255, 51, 102, 0.2)', color: '#ff3366', border: '1px solid rgba(255, 51, 102, 0.4)', borderRadius: 6, fontWeight: 600, cursor: 'pointer', transition: 'all 0.3s ease', textTransform: 'uppercase', letterSpacing: '1px' }">退出登录</button>
                </div>
            </div>

            <!-- 主区域 -->
            <div style="flex: 1; display: flex; flex-direction: column; background: rgba(10, 20, 40, 0.6); backdrop-filter: blur(10px); overflow: hidden;">
                <!-- 顶部栏 -->
                <div style="padding: 15px 20px; border-bottom: 1px solid rgba(0, 255, 255, 0.2); display: flex; justify-content: space-between; align-items: center; flex-shrink: 0;">
                    <span :style="{ fontSize: 20, fontWeight: 600, color: '#00ffff', textShadow: '0 0 10px rgba(0, 255, 255, 0.5)', letterSpacing: '1px' }">{{ currentRoomName }}</span>
                </div>

                <!-- 消息区域 -->
                <div ref="messagesContainer" :style="{ flex: 1, overflowY: 'auto', padding: '20px 30px', background: 'rgba(0, 10, 20, 0.5)', minHeight: 0, display: 'flex', flexDirection: 'column' }">
                    <div v-if="messages.length === 0" :style="{ textAlign: 'center', color: 'rgba(0, 255, 255, 0.5)', marginTop: 50 }">
                        <p>暂无消息，开始聊天吧！</p>
                    </div>

                    <div v-for="msg in messages" :key="msg.id || msg.content" :style="{ display: 'flex', marginBottom: 16, animation: 'fadeIn 0.3s ease', justifyContent: msg.user_id === currentUser?.id ? 'flex-end' : 'flex-start' }">
                        <div :style="{ maxWidth: '75%' }">
                            <div v-if="msg.type !== 'system'" :style="{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 4, justifyContent: msg.user_id === currentUser?.id ? 'flex-end' : 'flex-start' }">
                                <div :style="{ width: 28, height: 28, background: 'linear-gradient(135deg, #00ffff 0%, #0080ff 100%)', borderRadius: '50%', display: 'flex', alignItems: center, justifyContent: center, color: '#0a0a1a', fontSize: 12, fontWeight: 600, boxShadow: '0 0 10px rgba(0, 255, 255, 0.5)' }">
                                    {{ msg.avatar || msg.username?.charAt(0).toUpperCase() }}
                                </div>
                                <span :style="{ fontSize: 12, color: 'rgba(0, 255, 255, 0.8)', fontWeight: 500 }">{{ msg.username }}</span>
                                <span :style="{ fontSize: 11, color: 'rgba(0, 255, 255, 0.5)' }">{{ formatTime(msg.created_at) }}</span>
                            </div>
                            <div :style="{ padding: '12px 18px', borderRadius: 12, fontSize: 15, lineHeight: 1.6, wordWrap: 'break-word', wordBreak: 'break-word', background: msg.user_id === currentUser?.id ? 'linear-gradient(135deg, #00ffff 0%, #0080ff 100%)' : 'rgba(10, 30, 50, 0.9)', color: msg.user_id === currentUser?.id ? '#0a0a1a' : '#00ffff', border: msg.user_id === currentUser?.id ? 'none' : '1px solid rgba(0, 255, 255, 0.3)', borderBottomLeftRadius: msg.user_id === currentUser?.id ? 12 : 4, borderBottomRightRadius: msg.user_id === currentUser?.id ? 4 : 12, textShadow: msg.user_id === currentUser?.id ? 'none' : '0 0 5px rgba(0, 255, 255, 0.3)' }">
                                {{ msg.content }}
                            </div>
                        </div>
                    </div>
                </div>

                <!-- 输入区域 -->
                <div :style="{ padding: '18px 30px', borderTop: '1px solid rgba(0, 255, 255, 0.2)', background: 'rgba(10, 20, 40, 0.95)', flexShrink: 0 }">
                    <div style="display: flex; gap: 12px; align-items: center;">
                        <input ref="messageInput" v-model="inputMessage" @keydown.enter="handleEnter" type="text" maxlength="1000" :style="{ flex: 1, padding: '14px 20px', background: 'rgba(0, 20, 40, 0.8)', border: '1px solid rgba(0, 255, 255, 0.3)', borderRadius: 28, fontSize: 15, outline: 'none', transition: 'all 0.3s ease', color: '#ffffff', minWidth: 0 }" placeholder="输入消息..." />
                        <button @click="sendMessage" :disabled="!inputMessage.trim() || sending" :style="{ padding: '14px 32px', background: 'linear-gradient(135deg, #00ffff 0%, #0080ff 100%)', color: '#0a0a1a', border: 'none', borderRadius: 28, fontSize: 15, fontWeight: 600, cursor: (!inputMessage.trim() || sending) ? 'not-allowed' : 'pointer', transition: 'all 0.3s ease', opacity: (!inputMessage.trim() || sending) ? 0.6 : 1, textTransform: 'uppercase', letterSpacing: '1px', whiteSpace: 'nowrap' }">
                            {{ sending ? '发送中...' : '发送' }}
                        </button>
                    </div>
                </div>
            </div>

            <!-- 创建房间模态框 -->
            <div v-if="showCreateRoomModal" @click.self="showCreateRoomModal = false; resetNewRoom()" :style="{ position: 'fixed', top: 0, left: 0, width: '100%', height: '100%', background: 'rgba(0, 0, 0, 0.7)', zIndex: 1000, display: 'flex', alignItems: 'center', justifyContent: 'center', backdropFilter: 'blur(5px)' }">
                <div @click.stop :style="{ width: '90%', maxWidth: 480, background: 'rgba(10, 20, 40, 0.95)', border: '1px solid rgba(0, 255, 255, 0.3)', borderRadius: 12, padding: '24px', boxShadow: '0 0 30px rgba(0, 255, 255, 0.3)', animation: 'slideIn 0.3s ease' }">
                    <div :style="{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 20 }">
                        <h2 :style="{ margin: 0, fontSize: 20, fontWeight: 600, color: '#00ffff', textShadow: '0 0 10px rgba(0, 255, 255, 0.5)' }">创建新房间</h2>
                        <button @click="showCreateRoomModal = false; resetNewRoom()" :style="{ background: 'none', border: 'none', color: 'rgba(0, 255, 255, 0.6)', fontSize: 24, cursor: 'pointer', padding: 0, transition: 'all 0.2s ease' }" @mouseover="$event.target.style.color = '#00ffff'" @mouseout="$event.target.style.color = 'rgba(0, 255, 255, 0.6)'">×</button>
                    </div>

                    <div :style="{ display: 'flex', flexDirection: 'column', gap: 16 }">
                        <!-- 房间名称 -->
                        <div>
                            <label :style="{ display: 'block', fontSize: 13, fontWeight: 500, color: 'rgba(0, 255, 255, 0.8)', marginBottom: 6 }">房间名称 <span :style="{ color: '#ff3366' }">*</span></label>
                            <input
                                v-model="newRoom.name"
                                @input="validateRoomName"
                                type="text"
                                placeholder="输入房间名称（2-50个字符）"
                                maxlength="50"
                                :style="{ width: '100%', padding: '12px', background: 'rgba(0, 20, 40, 0.8)', border: newRoom.nameError ? '1px solid #ff3366' : '1px solid rgba(0, 255, 255, 0.3)', borderRadius: 6, fontSize: 14, outline: 'none', transition: 'all 0.3s ease', color: '#ffffff' }"
                                @focus="$event.target.style.borderColor = 'rgba(0, 255, 255, 0.6)'"
                                @blur="$event.target.style.borderColor = newRoom.nameError ? '#ff3366' : 'rgba(0, 255, 255, 0.3)'"
                            />
                            <div v-if="newRoom.nameError" :style="{ fontSize: 12, color: '#ff3366', marginTop: 4 }">{{ newRoom.nameError }}</div>
                            <div v-else :style="{ fontSize: 11, color: 'rgba(0, 255, 255, 0.5)', marginTop: 4 }">{{ newRoom.name.length }}/50 字符</div>
                        </div>

                        <!-- 房间描述 -->
                        <div>
                            <label :style="{ display: 'block', fontSize: 13, fontWeight: 500, color: 'rgba(0, 255, 255, 0.8)', marginBottom: 6 }">房间描述</label>
                            <textarea
                                v-model="newRoom.description"
                                placeholder="简单描述这个房间的用途（可选）"
                                rows="3"
                                maxlength="500"
                                :style="{ width: '100%', padding: '12px', background: 'rgba(0, 20, 40, 0.8)', border: '1px solid rgba(0, 255, 255, 0.3)', borderRadius: 6, fontSize: 14, outline: 'none', transition: 'all 0.3s ease', color: '#ffffff', resize: 'vertical', fontFamily: 'inherit' }"
                                @focus="$event.target.style.borderColor = 'rgba(0, 255, 255, 0.6)'"
                                @blur="$event.target.style.borderColor = 'rgba(0, 255, 255, 0.3)'"
                            ></textarea>
                            <div :style="{ fontSize: 11, color: 'rgba(0, 255, 255, 0.5)', marginTop: 4, textAlign: 'right' }">{{ newRoom.description.length }}/500 字符</div>
                        </div>

                        <!-- 分类 -->
                        <div>
                            <label :style="{ display: 'block', fontSize: 13, fontWeight: 500, color: 'rgba(0, 255, 255, 0.8)', marginBottom: 6 }">分类</label>
                            <select
                                v-model="newRoom.category"
                                :style="{ width: '100%', padding: '12px', background: 'rgba(0, 20, 40, 0.8)', border: '1px solid rgba(0, 255, 255, 0.3)', borderRadius: 6, fontSize: 14, outline: 'none', transition: 'all 0.3s ease', color: '#ffffff', cursor: 'pointer' }"
                            >
                                <option value="general">💬 通用聊天</option>
                                <option value="tech">💻 技术交流</option>
                                <option value="gaming">🎮 游戏讨论</option>
                                <option value="music">🎵 音乐分享</option>
                                <option value="movie">🎬 影视娱乐</option>
                                <option value="sports">⚽ 体育健身</option>
                                <option value="study">📚 学习交流</option>
                                <option value="other">🌟 其他</option>
                            </select>
                        </div>

                        <!-- 是否公开 -->
                        <div :style="{ display: 'flex', alignItems: 'center', gap: 8 }">
                            <input
                                v-model="newRoom.isPublic"
                                type="checkbox"
                                id="isPublic"
                                :style="{ width: 18, height: 18, cursor: 'pointer' }"
                            />
                            <label for="isPublic" :style="{ fontSize: 13, color: 'rgba(0, 255, 255, 0.8)', cursor: 'pointer', userSelect: 'none' }">公开房间（其他用户可以看到）</label>
                        </div>

                        <!-- 错误提示 -->
                        <div v-if="newRoom.error" :style="{ padding: '12px', background: 'rgba(255, 51, 102, 0.1)', border: '1px solid #ff3366', borderRadius: 6, fontSize: 13, color: '#ff3366' }">
                            {{ newRoom.error }}
                        </div>

                        <!-- 按钮 -->
                        <div :style="{ display: 'flex', gap: 10, marginTop: 8 }">
                            <button
                                @click="showCreateRoomModal = false; resetNewRoom()"
                                :style="{ flex: 1, padding: '12px', background: 'rgba(0, 20, 40, 0.8)', color: 'rgba(0, 255, 255, 0.8)', border: '1px solid rgba(0, 255, 255, 0.3)', borderRadius: 6, fontSize: 14, fontWeight: 600, cursor: 'pointer', transition: 'all 0.3s ease', textTransform: 'uppercase', letterSpacing: '1px' }"
                                @mouseover="$event.target.style.background = 'rgba(0, 40, 80, 0.8)'"
                                @mouseout="$event.target.style.background = 'rgba(0, 20, 40, 0.8)'"
                            >取消</button>
                            <button
                                @click="handleCreateRoom"
                                :disabled="newRoom.creating || !newRoom.name.trim()"
                                :style="{ flex: 1, padding: '12px', background: 'linear-gradient(135deg, #00ffff 0%, #0080ff 100%)', color: '#0a0a1a', border: 'none', borderRadius: 6, fontSize: 14, fontWeight: 600, cursor: (!newRoom.name.trim() || newRoom.creating) ? 'not-allowed' : 'pointer', transition: 'all 0.3s ease', opacity: (!newRoom.name.trim() || newRoom.creating) ? 0.6 : 1, textTransform: 'uppercase', letterSpacing: '1px', boxShadow: '0 0 15px rgba(0, 255, 255, 0.3)' }"
                            >{{ newRoom.creating ? '创建中...' : '创建房间' }}</button>
                        </div>
                    </div>
                </div>
            </div>

            <!-- Toast 通知 -->
            <div v-if="toast.show" :style="{ position: 'fixed', top: 20, right: 20, padding: '16px 24px', background: toast.type === 'success' ? 'rgba(0, 255, 136, 0.9)' : 'rgba(255, 51, 102, 0.9)', color: '#0a0a1a', borderRadius: 8, fontSize: 14, fontWeight: 600, zIndex: 2000, animation: 'slideIn 0.3s ease', boxShadow: '0 0 20px rgba(0, 255, 255, 0.3)' }">
                {{ toast.message }}
            </div>

            <!-- 头像选择器 -->
            <AvatarPicker
                :show="showAvatarPicker"
                :current-avatar="userAvatarId"
                @select="handleAvatarChange"
                @close="showAvatarPicker = false"
            />
        </div>
    </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted, nextTick, watch } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { debounce } from '@/utils/helpers'
import { getAvatarInfo } from '@/data/avatars'
import AvatarPicker from '@/components/AvatarPicker.vue'

const router = useRouter()
const authStore = useAuthStore()

const currentUser = ref(null)
const loading = ref(true)
const showAvatarPicker = ref(false)
const userAvatarId = ref(localStorage.getItem('userAvatarId') || '')
const currentRoomId = ref('general')
const globalLobbies = ref([])  // 全局大厅
const myCreatedLobbies = ref([])  // 用户创建的大厅
const globalPagination = ref({
    page: 1,
    pageSize: 20,
    total: 0,
    totalPages: 1
})
const globalExpanded = ref(true)
const myCreatedExpanded = ref(true)
const messages = ref([])
const inputMessage = ref('')
const sending = ref(false)
const ws = ref(null)
const messagesContainer = ref(null)
const messageInput = ref(null)
const currentOnlineCount = ref(0)
let heartbeatInterval = null
let reconnectAttempts = 0
const MAX_RECONNECT_ATTEMPTS = 5

// Search functionality
const searchQuery = ref('')
const isSearching = ref(false)
const showCreateRoomModal = ref(false)

// Toggle functions for collapsible sections
function toggleGlobalSection() {
    globalExpanded.value = !globalExpanded.value
}

function toggleMyCreatedSection() {
    myCreatedExpanded.value = !myCreatedExpanded.value
}

// New room form state
const newRoom = ref({
    name: '',
    description: '',
    category: 'general',
    isPublic: true,
    nameError: '',
    error: '',
    creating: false
})

// Toast notifications
const toast = ref({
    show: false,
    message: '',
    type: 'success'
})

const currentRoomName = computed(() => {
    const allRooms = [...globalLobbies.value, ...myCreatedLobbies.value]
    const room = allRooms.find(r => r.id === currentRoomId.value)
    return room ? room.name : '未知房间'
})

onMounted(async () => {
    await checkAuth()
    if (currentUser.value) {
        await loadRooms()
        connectWebSocket()
    }
    generateParticles()
    window.addEventListener('keydown', handleModalKeydown)
})

onUnmounted(() => {
    if (ws.value) {
        ws.value.close()
    }
    if (heartbeatInterval) {
        clearInterval(heartbeatInterval)
    }
    window.removeEventListener('keydown', handleModalKeydown)
})

async function checkAuth() {
    await authStore.fetchUser()
    if (!authStore.isAuthenticated) {
        router.push('/login')
        return
    }
    currentUser.value = authStore.user
    loading.value = false
}

async function loadRooms() {
    const token = authStore.token
    try {
        const { getCategorizedRooms } = await import('@/api/rooms')
        const data = await getCategorizedRooms(
            token,
            globalPagination.value.page,
            globalPagination.value.pageSize
        )

        globalLobbies.value = data.global_lobbies.map(room => ({
            id: room.room_id,
            name: room.name,
            users: room.member_count
        }))

        myCreatedLobbies.value = data.my_created_lobbies.map(room => ({
            id: room.room_id,
            name: room.name,
            users: room.member_count
        }))

        globalPagination.value.total = data.global_total
        globalPagination.value.totalPages = data.global_total_pages

        console.log('房间列表已加载（分类）')

        // ✅ 如果已有当前房间，立即连接WebSocket获取实时在线人数
        if (currentRoomId.value && !ws.value) {
            connectWebSocket()
        }
    } catch (error) {
        console.error('Failed to load categorized rooms:', error)
    }
}

// Debounced search function
const debouncedSearch = debounce(async (query) => {
    const token = authStore.token
    isSearching.value = true

    try {
        const { getCategorizedRooms } = await import('@/api/rooms')
        const data = await getCategorizedRooms(
            token,
            1,
            50,
            null,
            query
        )

        globalLobbies.value = data.global_lobbies.map(room => ({
            id: room.room_id,
            name: room.name,
            users: room.member_count
        }))

        myCreatedLobbies.value = data.my_created_lobbies.map(room => ({
            id: room.room_id,
            name: room.name,
            users: room.member_count
        }))
    } catch (error) {
        console.error('Search failed:', error)
    } finally {
        isSearching.value = false
    }
}, 300)

// Watch search query changes
watch(searchQuery, (newQuery) => {
    if (newQuery.trim() === '') {
        loadRooms() // Reset to all rooms
    } else {
        debouncedSearch(newQuery)
    }
})

function connectWebSocket() {
    const token = authStore.token
    if (!token) return

    try {
        ws.value = new WebSocket(`ws://localhost:8001/ws/${currentRoomId.value}?token=${token}`)

        ws.value.onopen = () => {
            console.log('✅ WebSocket connected to room:', currentRoomId.value)
            reconnectAttempts = 0  // 连接成功后重置
            // 立即请求当前房间的在线人数
            fetchOnlineCount()
            // 启动心跳
            startHeartbeat()
        }

        ws.value.onmessage = (event) => {
            try {
                const data = JSON.parse(event.data)
                console.log('📨 WebSocket收到消息:', data.type, data)
                handleMessage(data)
            } catch (error) {
                console.error('❌ Failed to parse message:', error)
            }
        }

        ws.value.onclose = () => {
            console.log('WebSocket closed')
            // ✅ 自动重连机制
            if (reconnectAttempts < MAX_RECONNECT_ATTEMPTS) {
                reconnectAttempts++
                console.log(`🔄 尝试重连... (${reconnectAttempts}/${MAX_RECONNECT_ATTEMPTS})`)
                setTimeout(() => {
                    connectWebSocket()
                }, 3000)  // 3秒后重连
            } else {
                console.error('❌ 达到最大重连次数，停止重连')
            }
        }
    } catch (error) {
        console.error('Failed to connect WebSocket:', error)
    }
}

function handleMessage(data) {
    console.log('🔄 处理消息类型:', data.type, data)

    if (data.type === 'message') {
        const messageExists = messages.value.some(msg =>
            msg.id === data.id ||
            (msg.content === data.content && msg.username === data.username && msg.type === 'message')
        )
        if (!messageExists) {
            messages.value.push(data)
            nextTick(() => scrollToBottom())
        }
    } else if (data.type === 'system') {
        // ✅ 检查系统消息是否重复
        const messageExists = messages.value.some(msg =>
            msg.content === data.content && msg.type === 'system'
        )
        if (!messageExists) {
            messages.value.push(data)
            nextTick(() => scrollToBottom())
        }
    } else if (data.type === 'online_count') {
        // 更新在线人数
        console.log('📊 收到在线人数更新消息:', data)
        currentOnlineCount.value = data.count
        // 在所有房间列表中查找并更新
        const allRooms = [...globalLobbies.value, ...myCreatedLobbies.value]
        const room = allRooms.find(r => r.id === data.room_id)
        if (room) {
            console.log(`✅ 更新房间 ${data.room_id} 在线人数: ${room.users} -> ${data.count}`)
            room.users = data.count
        } else {
            console.warn(`⚠️ 未找到房间 ${data.room_id} 在列表中`)
        }
    } else {
        console.log('❓ 未知消息类型:', data.type)
    }
}

function sendMessage() {
    const content = inputMessage.value.trim()
    if (!content || !ws.value || ws.value.readyState !== WebSocket.OPEN) return

    sending.value = true

    try {
        ws.value.send(JSON.stringify({
            type: 'message',
            content: content
        }))
        inputMessage.value = ''
    } catch (error) {
        console.error('Failed to send message:', error)
    } finally {
        sending.value = false
    }
}

function handleEnter(event) {
    if (!event.shiftKey) {
        event.preventDefault()
        sendMessage()
    }
}

function switchRoom(roomId) {
    if (roomId === currentRoomId.value) return

    if (ws.value) {
        ws.value.close()
    }

    currentRoomId.value = roomId
    messages.value = []
    connectWebSocket()
}

function scrollToBottom() {
    const container = messagesContainer.value
    if (container) {
        container.scrollTop = container.scrollHeight
    }
}

function formatTime(timestamp) {
    if (!timestamp) return ''
    const date = new Date(timestamp)
    const hours = date.getHours().toString().padStart(2, '0')
    const minutes = date.getMinutes().toString().padStart(2, '0')
    return `${hours}:${minutes}`
}

function goBack() {
    router.push('/')
}

function handleLogout() {
    if (ws.value) {
        ws.value.close()
    }
    if (heartbeatInterval) {
        clearInterval(heartbeatInterval)
    }
    authStore.logout()
    router.push('/login')
}

// 获取房间在线人数
async function fetchOnlineCount() {
    const token = authStore.token
    if (!token || !currentRoomId.value) {
        console.log('⚠️ 无法获取在线人数: token或room_id缺失')
        return
    }

    console.log(`🔍 正在获取房间 ${currentRoomId.value} 的在线人数...`)

    try {
        const response = await fetch(`/api/rooms/${currentRoomId.value}/online`, {
            headers: { 'Authorization': `Bearer ${token}` }
        })
        if (response.ok) {
            const data = await response.json()
            console.log('✅ API返回在线人数:', data)

            currentOnlineCount.value = data.count
            // 更新房间列表中的在线人数
            const allRooms = [...globalLobbies.value, ...myCreatedLobbies.value]
            const room = allRooms.find(r => r.id === data.room_id)
            if (room) {
                console.log(`✅ 更新房间显示: ${room.name} 在线人数 ${room.users} -> ${data.count}`)
                room.users = data.count
            } else {
                console.warn(`⚠️ 房间列表中未找到: ${data.room_id}`)
            }
        } else {
            console.error('❌ API请求失败:', response.status)
        }
    } catch (error) {
        console.error('❌ 获取在线人数异常:', error)
    }
}

// 心跳发送
function startHeartbeat() {
    if (heartbeatInterval) {
        clearInterval(heartbeatInterval)
    }

    heartbeatInterval = setInterval(() => {
        if (ws.value && ws.value.readyState === WebSocket.OPEN) {
            try {
                ws.value.send(JSON.stringify({ type: 'heartbeat' }))
                console.log('心跳已发送')
            } catch (error) {
                console.error('发送心跳失败:', error)
            }
        }
    }, 30000) // 每30秒发送一次心跳
}

// 生成粒子背景
function generateParticles() {
    const particlesContainer = document.getElementById('particles-chat')
    if (!particlesContainer) return

    const particleCount = 50

    for (let i = 0; i < particleCount; i++) {
        const particle = document.createElement('div')

        const size = Math.random() * 4 + 1
        const left = Math.random() * 100
        const delay = Math.random() * 15
        const duration = Math.random() * 10 + 10

        particle.style.cssText = `
            position: absolute;
            background: #00ffff;
            border-radius: 50%;
            animation: float ${duration}s infinite linear;
            opacity: 0.6;
            width: ${size}px;
            height: ${size}px;
            left: ${left}%;
            animation-delay: ${delay}s;
        `

        particlesContainer.appendChild(particle)
    }
}

// Validate room name
function validateRoomName() {
    const name = newRoom.value.name.trim()
    newRoom.value.nameError = ''

    if (!name) {
        newRoom.value.nameError = '房间名称不能为空'
        return false
    }

    if (name.length < 2) {
        newRoom.value.nameError = '房间名称至少需要2个字符'
        return false
    }

    if (name.length > 50) {
        newRoom.value.nameError = '房间名称不能超过50个字符'
        return false
    }

    return true
}

// Reset new room form
function resetNewRoom() {
    newRoom.value = {
        name: '',
        description: '',
        category: 'general',
        isPublic: true,
        nameError: '',
        error: '',
        creating: false
    }
}

// Show toast notification
function showToast(message, type = 'success') {
    toast.value = { show: true, message, type }
    setTimeout(() => {
        toast.value.show = false
    }, 3000)
}

// Handle room creation
async function handleCreateRoom() {
    if (!validateRoomName()) return

    const token = authStore.token
    newRoom.value.creating = true
    newRoom.value.error = ''

    try {
        const response = await fetch('/api/rooms', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${token}`
            },
            body: JSON.stringify({
                name: newRoom.value.name.trim(),
                description: newRoom.value.description.trim(),
                category: newRoom.value.category,
                is_public: newRoom.value.isPublic
            })
        })

        if (response.ok) {
            const data = await response.json()
            // 添加到"我创建的大厅"列表
            myCreatedLobbies.value.unshift({
                id: data.room_id,
                name: data.name,
                users: 0
            })
            // Clear search if active
            if (searchQuery.value) {
                searchQuery.value = ''
                await loadRooms()
            }
            // Switch to new room
            switchRoom(data.room_id)
            // Show success message
            showToast(`房间 "${newRoom.value.name}" 创建成功！`)
            // Close modal and reset
            showCreateRoomModal.value = false
            resetNewRoom()
        } else {
            const error = await response.json()
            newRoom.value.error = error.detail || '创建房间失败，请稍后重试'
        }
    } catch (error) {
        console.error('Failed to create room:', error)
        newRoom.value.error = '网络错误，请检查连接后重试'
    } finally {
        newRoom.value.creating = false
    }
}

// Handle avatar change
async function handleAvatarChange(avatar) {
    userAvatarId.value = avatar.id
    localStorage.setItem('userAvatarId', avatar.id)

    // 调用后端API持久化
    try {
        const token = authStore.token
        const response = await fetch('/api/user/avatar', {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${token}`
            },
            body: JSON.stringify({ avatar: avatar.emoji })
        })

        if (response.ok) {
            showToast(`头像已切换为 ${avatar.name}`, 'success')
        } else {
            showToast('头像保存失败，但本地已更新', 'warning')
        }
    } catch (error) {
        console.error('Failed to update avatar:', error)
        showToast('头像已保存到本地', 'info')
    }

    showAvatarPicker.value = false
}

// Get current user avatar emoji
function getCurrentUserAvatar() {
    if (userAvatarId.value) {
        const info = getAvatarInfo(userAvatarId.value)
        return info ? info.emoji : null
    }
    return null
}

// Keyboard support for modal
function handleModalKeydown(event) {
    if (event.key === 'Escape') {
        if (showCreateRoomModal.value) {
            showCreateRoomModal.value = false
            resetNewRoom()
        }
        if (showAvatarPicker.value) {
            showAvatarPicker.value = false
        }
    }
}
</script>

<style>
@keyframes spin {
    to { transform: rotate(360deg); }
}

@keyframes fadeIn {
    from { opacity: 0; transform: translateY(10px); }
    to { opacity: 1; transform: translateY(0); }
}

@keyframes gridMove {
    0% { transform: perspective(500px) rotateX(60deg) translateY(0); }
    100% { transform: perspective(500px) rotateX(60deg) translateY(50px); }
}

@keyframes float {
    0% { transform: translateY(100vh) rotate(0deg); opacity: 0; }
    10% { opacity: 0.6; }
    90% { opacity: 0.6; }
    100% { transform: translateY(-100vh) rotate(720deg); opacity: 0; }
}

@keyframes slideIn {
    from {
        transform: translateX(400px);
        opacity: 0;
    }
    to {
        transform: translateX(0);
        opacity: 1;
    }
}
</style>
