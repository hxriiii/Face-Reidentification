document.addEventListener('DOMContentLoaded', () => {
    const extractBtn = document.getElementById('extract-btn');
    const youtubeInput = document.getElementById('youtube-url');
    const loadingState = document.getElementById('loading-state');
    const resultsSection = document.getElementById('results-section');

    extractBtn.addEventListener('click', async () => {
        const url = youtubeInput.value.trim();
        
        if (!url) {
            alert('Please enter a YouTube URL first.');
            return;
        }

        if (!url.includes('youtube.com') && !url.includes('youtu.be')) {
            alert('Please enter a valid YouTube URL.');
            return;
        }

        try {
            const response = await fetch('http://localhost:8000/process', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ url: url })
            });
            const data = await response.json();
            
            if (data.success) {
                // Clear existing
                const mainFacesGrid = document.getElementById('main-faces-grid');
                const occurrencesGrid = document.getElementById('occurrences-grid');
                const profilesView = document.getElementById('profiles-view');
                const detailsView = document.getElementById('details-view');
                const backBtn = document.getElementById('back-btn');
                
                mainFacesGrid.innerHTML = '';
                profilesView.classList.remove('hidden');
                detailsView.classList.add('hidden');
                
                // Back button listener
                backBtn.onclick = () => {
                    detailsView.classList.add('hidden');
                    profilesView.classList.remove('hidden');
                };
                
                if (data.faces.length === 0) {
                    mainFacesGrid.innerHTML = '<p style="color:#C85A17; font-weight:bold;">No faces detected in the video.</p>';
                } else {
                    data.faces.forEach(f => {
                        const card = document.createElement('div');
                        card.className = 'face-card';
                        card.style.cursor = 'pointer';
                        card.innerHTML = `
                            <div class="face-image-wrapper">
                                <img src="${f.image}" alt="Extracted Face">
                            </div>
                            <div class="face-info">
                                <p class="timestamp">Appears at ${f.timestamp}</p>
                                <p style="font-size: 0.8rem; color: #666; margin-top: 5px;">${f.occurrences.length} occurrences</p>
                            </div>
                        `;
                        
                        card.addEventListener('click', () => {
                            // Show occurrences
                            occurrencesGrid.innerHTML = '';
                            f.occurrences.forEach(occ => {
                                const occCard = document.createElement('div');
                                occCard.className = 'face-card';
                                occCard.innerHTML = `
                                    <div class="face-image-wrapper">
                                        <img src="${occ.image}" alt="Face Occurrence">
                                    </div>
                                    <div class="face-info">
                                        <p class="timestamp">Appears at ${occ.timestamp}</p>
                                    </div>
                                `;
                                occurrencesGrid.appendChild(occCard);
                            });
                            
                            profilesView.classList.add('hidden');
                            detailsView.classList.remove('hidden');
                            detailsView.scrollIntoView({ behavior: 'smooth', block: 'start' });
                        });
                        
                        mainFacesGrid.appendChild(card);
                    });
                }
                
                loadingState.classList.add('hidden');
                resultsSection.classList.remove('hidden');
                resultsSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
            } else {
                alert('Error processing video: ' + data.error);
                loadingState.classList.add('hidden');
            }
        } catch (error) {
            console.error(error);
            alert('Failed to connect to backend server. Ensure the python backend is running.');
            loadingState.classList.add('hidden');
        }
    });
});
