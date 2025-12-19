// 在 search() 方法中，更新 API 调用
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

        // 使用绝对路径调用 API
        const apiUrl = `/api/search?${params}`;
        console.log('请求URL:', apiUrl);

        const response = await fetch(apiUrl);
        const data = await response.json();

        if (data.success) {
            this.currentGames = data.results;
            this.displayResults();
        } else {
            throw new Error(data.error || '搜索失败');
        }
    } catch (error) {
        console.error('搜索错误:', error);
        this.showError(error.message);
    } finally {
        this.hideLoading();
    }
}

// 在 getDownloads() 方法中，同样更新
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
        console.error('获取下载错误:', error);
        this.showError(error.message);
    } finally {
        this.hideLoading();
    }
}