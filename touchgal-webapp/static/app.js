// static/app.js
class TouchGalApp {
    constructor() {
        this.currentGames = [];
        this.currentKeyword = '';
        this.currentNSFW = false;
        this.currentLimit = 15;

        this.initElements();
        this.bindEvents();
    }

    initElements() {
        this.searchInput = document.getElementById('searchInput');
        this.searchBtn = document.getElementById('searchBtn');
        this.nsfwCheckbox = document.getElementById('nsfwCheckbox');
        this.limitSelect = document.getElementById('limitSelect');
        this.loading = document.getElementById('loading');
        this.resultsSection = document.getElementById('resultsSection');
        this.downloadsSection = document.getElementById('downloadsSection');
        this.gamesGrid = document.getElementById('gamesGrid');
        this.downloadsList = document.getElementById('downloadsList');
        this.resultsTitle = document.getElementById('resultsTitle');
        this.downloadsTitle = document.getElementById('downloadsTitle');
        this.backBtn = document.getElementById('backBtn');
        this.emptyState = document.getElementById('emptyState');
    }

    bindEvents() {
        this.searchBtn.addEventListener('click', () => this.search());
        this.searchInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') this.search();
        });
        this.backBtn.addEventListener('click', () => this.showResults());
    }

    async search() {
        const keyword = this.searchInput.value.trim();
        if (!keyword) {
            alert('请输入搜索关键词');
            return;
        }

        this.currentKeyword = keyword;
        this.currentNSFW = this.nsfwCheckbox.checked;
        this.currentLimit = parseInt(this.limitSelect.value);

        this.showLoading();

        try {
            const params = new URLSearchParams({
                keyword,
                limit: this.currentLimit,
                nsfw: this.currentNSFW
            });

            const response = await fetch(`/api/search?${params}`);
            const data = await response.json();

            if (data.success) {
                this.currentGames = data.results;
                this.displayResults();
            } else {
                throw new Error(data.error || '搜索失败');
            }
        } catch (error) {
            this.showError(error.message);
        } finally {
            this.hideLoading();
        }
    }

    displayResults() {
        this.hideEmptyState();
        this.hideDownloads();
        this.showResults();

        this.resultsTitle.textContent = `找到 ${this.currentGames.length} 个相关游戏`;
        this.gamesGrid.innerHTML = '';

        this.currentGames.forEach(game => {
            const gameCard = this.createGameCard(game);
            this.gamesGrid.appendChild(gameCard);
        });
    }

    createGameCard(game) {
        const card = document.createElement('div');
        card.className = 'game-card';

        const imageUrl = game.banner || '';

        card.innerHTML = `
            <div class="game-image">
                <img src="${imageUrl}" alt="${game.name}"
                     onerror="this.style.display='none'">
            </div>
            <div class="game-content">
                <h3 class="game-title">${this.escapeHtml(game.name)}</h3>
                <div class="game-meta">
                    ${game.platform.map(p => `<span class="game-tag">${this.escapeHtml(p)}</span>`).join('')}
                    ${game.language.map(l => `<span class="game-tag">${this.escapeHtml(l)}</span>`).join('')}
                </div>
                <p class="game-description">${this.escapeHtml(game.description || '暂无描述')}</p>
                <div class="game-actions">
                    <button class="view-info" onclick="app.showGameInfo(${game.id})">
                        <i class="fas fa-info-circle"></i> 详情
                    </button>
                    <button class="downloads-btn" onclick="app.getDownloads(${game.id}, '${this.escapeHtml(game.name)}')">
                        <i class="fas fa-download"></i> 下载
                    </button>
                </div>
            </div>
        `;

        return card;
    }

    async getDownloads(gameId, gameName) {
        this.showLoading();

        try {
            const response = await fetch(`/api/download?id=${gameId}`);
            const data = await response.json();

            if (data.success) {
                this.displayDownloads(data.results, gameName);
            } else {
                throw new Error(data.error || '获取下载信息失败');
            }
        } catch (error) {
            this.showError(error.message);
        } finally {
            this.hideLoading();
        }
    }

    displayDownloads(downloads, gameName) {
        this.hideResults();
        this.showDownloads();

        this.downloadsTitle.textContent = `${this.escapeHtml(gameName)} - 下载资源`;
        this.downloadsList.innerHTML = '';

        if (downloads.length === 0) {
            this.downloadsList.innerHTML = `
                <div class="empty-state">
                    <i class="fas fa-download fa-3x"></i>
                    <h3>暂无下载资源</h3>
                    <p>该游戏目前没有可用的下载资源</p>
                </div>
            `;
            return;
        }

        downloads.forEach(download => {
            const downloadItem = this.createDownloadItem(download);
            this.downloadsList.appendChild(downloadItem);
        });
    }

    createDownloadItem(download) {
        const item = document.createElement('div');
        item.className = 'download-item';

        const platforms = download.platform || [];
        const languages = download.language || [];

        item.innerHTML = `
            <div class="download-header">
                <h4 class="download-name">${this.escapeHtml(download.name)}</h4>
                <span class="download-size">${download.size}</span>
            </div>
            <div class="download-meta">
                <span><i class="fas fa-desktop"></i> ${platforms.join(', ') || '未知'}</span>
                <span><i class="fas fa-language"></i> ${languages.join(', ') || '未知'}</span>
            </div>
            <div class="download-content">
                <a href="${download.content}" target="_blank" class="download-link">
                    <i class="fas fa-link"></i> ${download.content}
                </a>
                <div class="download-info">
                    <div class="info-item">
                        <span class="info-label">提取码:</span>
                        <span class="info-value">${this.escapeHtml(download.code)}</span>
                    </div>
                    <div class="info-item">
                        <span class="info-label">解压码:</span>
                        <span class="info-value">${this.escapeHtml(download.password)}</span>
                    </div>
                    <div class="info-item">
                        <span class="info-label">备注:</span>
                        <span class="info-value">${this.escapeHtml(download.note)}</span>
                    </div>
                </div>
            </div>
        `;

        return item;
    }

    showGameInfo(gameId) {
        const game = this.currentGames.find(g => g.id === gameId);
        if (!game) return;

        let info = `游戏名称: ${game.name}\n\n`;
        info += `ID: ${game.id}\n`;
        info += `平台: ${(game.platform || []).join(', ')}\n`;
        info += `语言: ${(game.language || []).join(', ')}\n`;
        if (game.developer) info += `开发商: ${game.developer}\n`;
        if (game.publisher) info += `发行商: ${game.publisher}\n`;
        if (game.release_date) info += `发行日期: ${game.release_date}\n`;
        if (game.description) info += `\n描述: ${game.description}`;

        alert(info);
    }

    showLoading() {
        this.loading.style.display = 'block';
        this.emptyState.style.display = 'none';
        this.resultsSection.style.display = 'none';
        this.downloadsSection.style.display = 'none';
    }

    hideLoading() {
        this.loading.style.display = 'none';
    }

    showResults() {
        this.resultsSection.style.display = 'block';
        this.downloadsSection.style.display = 'none';
        this.emptyState.style.display = 'none';
    }

    hideResults() {
        this.resultsSection.style.display = 'none';
    }

    showDownloads() {
        this.downloadsSection.style.display = 'block';
        this.resultsSection.style.display = 'none';
    }

    hideDownloads() {
        this.downloadsSection.style.display = 'none';
    }

    hideEmptyState() {
        this.emptyState.style.display = 'none';
    }

    showError(message) {
        alert(`错误: ${message}`);
    }

    escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }
}

// 初始化应用
let app;
window.addEventListener('DOMContentLoaded', () => {
    app = new TouchGalApp();
    window.app = app;
});