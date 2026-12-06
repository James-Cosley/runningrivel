let raceData = null;

async function loadData() {
  try {
    const response = await fetch('data/races.json');
    raceData = await response.json();
    document.getElementById('last-updated').textContent = `Last synced: ${raceData.last_updated}`;
    renderRaces('');
  } catch (error) {
    document.getElementById('last-updated').textContent = 'Error loading race data.';
  }
}

function searchRunner() {
  const query = document.getElementById('runner-input').value.trim().toLowerCase();
  renderRaces(query);
}

function renderRaces(runnerName) {
  const upcomingContainer = document.getElementById('upcoming-list');
  const completedContainer = document.getElementById('completed-list');
  
  upcomingContainer.innerHTML = '';
  completedContainer.innerHTML = '';

  if (!raceData) return;

  raceData.races.forEach(race => {
    if (race.status === 'upcoming') {
      const isMatch = !runnerName || race.athletes.some(a => a.toLowerCase().includes(runnerName));
      if (isMatch) {
        upcomingContainer.innerHTML += `
          <div class="card">
            <h3>${race.meet_name}</h3>
            <p><strong>Date:</strong> ${race.date}</p>
            <p><strong>Location:</strong> ${race.location}</p>
            <p><strong>Runners:</strong> ${race.athletes.join(', ')}</p>
          </div>
        `;
      }
    } else if (race.status === 'completed') {
      const matchingResults = race.results.filter(r => !runnerName || r.athlete.toLowerCase().includes(runnerName));
      if (matchingResults.length > 0) {
        const resultsHtml = matchingResults.map(r => `<p>${r.athlete} (${r.event}): <strong>${r.time}</strong></p>`).join('');
        completedContainer.innerHTML += `
          <div class="card">
            <h3>${race.meet_name}</h3>
            <p><strong>Date:</strong> ${race.date}</p>
            ${resultsHtml}
          </div>
        `;
      }
    }
  });

  if (!upcomingContainer.innerHTML) upcomingContainer.innerHTML = '<p>No upcoming races found for this runner.</p>';
  if (!completedContainer.innerHTML) completedContainer.innerHTML = '<p>No completed races found for this runner.</p>';
}

document.getElementById('runner-input').addEventListener('keypress', (e) => {
  if (e.key === 'Enter') searchRunner();
});

loadData();
