document.addEventListener('DOMContentLoaded', () => {
    const citySelect = document.getElementById('city-select');
    const fetchBtn = document.getElementById('fetch-weather-btn');
    const weatherDisplay = document.getElementById('weather-display');
    const loadingSpinner = document.getElementById('loading-spinner');
    const errorMessage = document.getElementById('error-message');

    // Interval timer for the clock
    let timeInterval;

    const fetchWeather = async () => {
        const selectedCity = citySelect.value;
        if (!selectedCity) {
            errorMessage.textContent = 'Please select a city first.';
            errorMessage.classList.remove('hidden');
            return;
        }

        // --- UI updates for loading state ---
        weatherDisplay.classList.add('hidden');
        errorMessage.classList.add('hidden');
        loadingSpinner.classList.remove('hidden');
        if (timeInterval) clearInterval(timeInterval);

        try {
            const response = await fetch('/get_weather', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ city: selectedCity }),
            });

            if (!response.ok) {
                const errorData = await response.json();
                throw new Error(errorData.error || 'Failed to fetch weather data.');
            }

            const data = await response.json();
            updateUI(data);

        } catch (error) {
            console.error('Error:', error);
            errorMessage.textContent = `Error: ${error.message}`;
            errorMessage.classList.remove('hidden');
        } finally {
            loadingSpinner.classList.add('hidden');
        }
    };

    const updateUI = (data) => {
        document.getElementById('city-name').textContent = data.city;
        document.getElementById('temperature').textContent = data.temperature;
        document.getElementById('weather-description').textContent = data.description;
        document.getElementById('humidity').textContent = data.humidity;
        document.getElementById('wind-speed').textContent = data.wind_speed;
        document.getElementById('air-quality').textContent = data.air_quality_meaning;
        document.getElementById('aqi-value').textContent = `AQI: ${data.air_quality_index}`;
        
        // Update weather icon
        const iconUrl = `http://openweathermap.org/img/wn/${data.icon}@2x.png`;
        document.getElementById('weather-icon').src = iconUrl;
        
        // Start the local time clock
        updateLocalTime(data.timezone);
        timeInterval = setInterval(() => updateLocalTime(data.timezone), 1000);

        weatherDisplay.classList.remove('hidden');
    };

    const updateLocalTime = (timezoneOffset) => {
        const now = new Date();
        const utc = now.getTime() + (now.getTimezoneOffset() * 60000);
        const localTime = new Date(utc + (timezoneOffset * 1000));
        
        const options = {
            hour: '2-digit',
            minute: '2-digit',
            second: '2-digit',
            hour12: true
        };
        document.getElementById('local-time').textContent = localTime.toLocaleTimeString('en-US', options);
    };

    fetchBtn.addEventListener('click', fetchWeather);
});
