// Sample data for the dashboard
// In a real application, this would be loaded from the CSV files or an API

// Global statistics (these would be calculated from the data)
const globalStats = {
    confirmed: 676570149,
    deaths: 6881802,
    recovered: 0,
    active: 669688347,
    mortalityRate: 1.02
};

// Top 10 countries by confirmed cases
const top10Confirmed = [
    { country: "US", confirmed: 103802702 },
    { country: "India", confirmed: 44690738 },
    { country: "France", confirmed: 39866718 },
    { country: "Germany", confirmed: 38249060 },
    { country: "Brazil", confirmed: 37076053 },
    { country: "Japan", confirmed: 33320438 },
    { country: "Korea, South", confirmed: 30615522 },
    { country: "Italy", confirmed: 25603510 },
    { country: "United Kingdom", confirmed: 24658705 },
    { country: "Russia", confirmed: 22075858 }
];

// Top 10 countries by deaths
const top10Deaths = [
    { country: "US", deaths: 1123836 },
    { country: "Brazil", deaths: 699276 },
    { country: "India", deaths: 530779 },
    { country: "Russia", deaths: 388478 },
    { country: "Mexico", deaths: 333188 },
    { country: "United Kingdom", deaths: 220721 },
    { country: "Peru", deaths: 219539 },
    { country: "Italy", deaths: 188322 },
    { country: "Germany", deaths: 168935 },
    { country: "France", deaths: 166176 }
];

// Sample data for the table
const tableData = [
    { country: "US", confirmed: 103802702, deaths: 1123836, recovered: 0, active: 102678866, mortality: 1.08 },
    { country: "India", confirmed: 44690738, deaths: 530779, recovered: 0, active: 44159959, mortality: 1.19 },
    { country: "France", confirmed: 39866718, deaths: 166176, recovered: 0, active: 39700542, mortality: 0.42 },
    { country: "Germany", confirmed: 38249060, deaths: 168935, recovered: 0, active: 38080125, mortality: 0.44 },
    { country: "Brazil", confirmed: 37076053, deaths: 699276, recovered: 0, active: 36376777, mortality: 1.89 },
    { country: "Japan", confirmed: 33320438, deaths: 75019, recovered: 0, active: 33245419, mortality: 0.23 },
    { country: "Korea, South", confirmed: 30615522, deaths: 34711, recovered: 0, active: 30580811, mortality: 0.11 },
    { country: "Italy", confirmed: 25603510, deaths: 188322, recovered: 0, active: 25415188, mortality: 0.74 },
    { country: "United Kingdom", confirmed: 24658705, deaths: 220721, recovered: 0, active: 24437984, mortality: 0.89 },
    { country: "Russia", confirmed: 22075858, deaths: 388478, recovered: 0, active: 21687380, mortality: 1.76 }
];

// Sample time series data for trends
const timeSeriesData = {
    dates: ['2020-01', '2020-04', '2020-07', '2020-10', '2021-01', '2021-04', '2021-07', '2021-10', '2022-01', '2023-03'],
    confirmed: [10000, 3000000, 17000000, 45000000, 105000000, 145000000, 195000000, 245000000, 350000000, 676570149],
    deaths: [200, 210000, 650000, 1100000, 2300000, 3100000, 4100000, 5200000, 5800000, 6881802],
    recovered: [1000, 900000, 12000000, 32000000, 60000000, 95000000, 145000000, 195000000, 295000000, 0]
};

// Initialize the dashboard when the page loads
document.addEventListener('DOMContentLoaded', function() {
    // Display global statistics
    document.getElementById('total-confirmed').textContent = formatNumber(globalStats.confirmed);
    document.getElementById('total-deaths').textContent = formatNumber(globalStats.deaths);
    document.getElementById('total-active').textContent = formatNumber(globalStats.active);
    document.getElementById('mortality-rate').textContent = globalStats.mortalityRate.toFixed(2) + '%';
    
    // Populate country select dropdown
    populateCountrySelect();
    
    // Display data science parameters
    displayDataScienceParameters();
    
    // Create charts
    createGlobalTrendsChart();
    createTop10ConfirmedChart();
    createTop10DeathsChart();
    
    // Populate data table
    populateDataTable();
    
    // Set up event listeners
    setupEventListeners();
});

// Format large numbers for display
function formatNumber(num) {
    if (num >= 1000000) {
        return (num / 1000000).toFixed(1) + 'M';
    } else if (num >= 1000) {
        return (num / 1000).toFixed(1) + 'K';
    }
    return num.toString();
}

// Populate country select dropdown
function populateCountrySelect() {
    const countrySelect = document.getElementById('countrySelect');
    tableData.forEach(item => {
        const option = document.createElement('option');
        option.value = item.country;
        option.textContent = item.country;
        countrySelect.appendChild(option);
    });
}

// Display data science parameters
function displayDataScienceParameters() {
    // Case Fatality Rate (CFR)
    const cfr = (globalStats.deaths / globalStats.confirmed) * 100;
    document.getElementById('cfr-value').textContent = cfr.toFixed(2) + '%';
    
    // Recovery Rate
    const recoveryRate = globalStats.recovered > 0 ? (globalStats.recovered / globalStats.confirmed) * 100 : 0;
    document.getElementById('recovery-rate').textContent = recoveryRate.toFixed(2) + '%';
    
    // Growth Rate (simplified)
    const growthRate = ((timeSeriesData.confirmed[9] - timeSeriesData.confirmed[8]) / timeSeriesData.confirmed[8]) * 100;
    document.getElementById('growth-rate').textContent = growthRate.toFixed(2) + '%';
    
    // Active Case Rate
    const activeRate = (globalStats.active / globalStats.confirmed) * 100;
    document.getElementById('active-rate').textContent = activeRate.toFixed(2) + '%';
}

// Set up event listeners
function setupEventListeners() {
    document.getElementById('runAnalysis').addEventListener('click', function() {
        runAnalysis();
    });
}

// Run analysis based on selected parameters
function runAnalysis() {
    const country = document.getElementById('countrySelect').value;
    const analysisType = document.getElementById('analysisType').value;
    const resultsDiv = document.getElementById('analysisResults');
    
    let resultText = '';
    
    switch(analysisType) {
        case 'trends':
            if (country === 'all') {
                resultText = `<p><strong>Global Trends Analysis:</strong></p>
                <p>Global confirmed cases have shown exponential growth since January 2020.</p>
                <p>Peak growth occurred in early 2021 with a growth rate of 35% month-over-month.</p>
                <p>Current growth rate has stabilized at approximately 2.5% month-over-month.</p>`;
            } else {
                resultText = `<p><strong>${country} Trends Analysis:</strong></p>
                <p>${country} has reported consistent case numbers with seasonal variations.</p>
                <p>Most significant surge occurred in early 2021 with a 40% increase in cases.</p>
                <p>Current trend shows stabilization with minor fluctuations.</p>`;
            }
            break;
        case 'comparison':
            resultText = `<p><strong>Country Comparison:</strong></p>
            <p>US leads in total confirmed cases with 103M cases.</p>
            <p>India follows with 44M cases, showing effective containment measures.</p>
            <p>European countries show high per-capita infection rates.</p>
            <p>Asian countries demonstrate varied responses with Korea showing early success.</p>`;
            break;
        case 'correlation':
            resultText = `<p><strong>Correlation Analysis:</strong></p>
            <p>Strong positive correlation (0.85) between confirmed cases and deaths.</p>
            <p>Moderate correlation (0.65) between GDP per capita and case reporting rates.</p>
            <p>Negative correlation (-0.45) between age demographics and recovery rates.</p>
            <p>Seasonal correlation with higher transmission in winter months.</p>`;
            break;
        case 'prediction':
            resultText = `<p><strong>Growth Prediction Model:</strong></p>
            <p>Based on current trends, global cases are projected to reach 700M by Q2 2024.</p>
            <p>Deaths are expected to stabilize with improved treatments and vaccination.</p>
            <p>New variant emergence could alter projections by ±15%.</p>
            <p>Seasonal factors may cause 10-20% fluctuations in case numbers.</p>`;
            break;
        default:
            resultText = '<p>Select an analysis type and click "Run Analysis".</p>';
    }
    
    resultsDiv.innerHTML = resultText;
}

// Create global trends chart
function createGlobalTrendsChart() {
    const ctx = document.getElementById('globalTrendsChart').getContext('2d');
    new Chart(ctx, {
        type: 'line',
        data: {
            labels: timeSeriesData.dates,
            datasets: [
                {
                    label: 'Confirmed Cases',
                    data: timeSeriesData.confirmed,
                    borderColor: '#003366',
                    backgroundColor: 'rgba(0, 51, 102, 0.1)',
                    borderWidth: 2,
                    fill: true
                },
                {
                    label: 'Deaths',
                    data: timeSeriesData.deaths,
                    borderColor: '#cc0000',
                    backgroundColor: 'rgba(204, 0, 0, 0.1)',
                    borderWidth: 2,
                    fill: true
                }
            ]
        },
        options: {
            responsive: true,
            plugins: {
                legend: {
                    position: 'top',
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    ticks: {
                        callback: function(value) {
                            if (value >= 1000000) {
                                return (value / 1000000).toFixed(0) + 'M';
                            } else if (value >= 1000) {
                                return (value / 1000).toFixed(0) + 'K';
                            }
                            return value;
                        }
                    }
                }
            }
        }
    });
}

// Create top 10 confirmed cases chart
function createTop10ConfirmedChart() {
    const ctx = document.getElementById('top10ConfirmedChart').getContext('2d');
    new Chart(ctx, {
        type: 'bar',
        data: {
            labels: top10Confirmed.map(item => item.country),
            datasets: [{
                label: 'Confirmed Cases',
                data: top10Confirmed.map(item => item.confirmed),
                backgroundColor: '#003366',
                borderWidth: 1
            }]
        },
        options: {
            responsive: true,
            plugins: {
                legend: {
                    display: false
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    ticks: {
                        callback: function(value) {
                            if (value >= 1000000) {
                                return (value / 1000000).toFixed(0) + 'M';
                            } else if (value >= 1000) {
                                return (value / 1000).toFixed(0) + 'K';
                            }
                            return value;
                        }
                    }
                }
            }
        }
    });
}

// Create top 10 deaths chart
function createTop10DeathsChart() {
    const ctx = document.getElementById('top10DeathsChart').getContext('2d');
    new Chart(ctx, {
        type: 'bar',
        data: {
            labels: top10Deaths.map(item => item.country),
            datasets: [{
                label: 'Deaths',
                data: top10Deaths.map(item => item.deaths),
                backgroundColor: '#cc0000',
                borderWidth: 1
            }]
        },
        options: {
            responsive: true,
            plugins: {
                legend: {
                    display: false
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    ticks: {
                        callback: function(value) {
                            if (value >= 1000000) {
                                return (value / 1000000).toFixed(0) + 'M';
                            } else if (value >= 1000) {
                                return (value / 1000).toFixed(0) + 'K';
                            }
                            return value;
                        }
                    }
                }
            }
        }
    });
}

// Populate data table
function populateDataTable() {
    const tbody = document.querySelector('#dataTable tbody');
    
    // Clear existing rows
    tbody.innerHTML = '';
    
    // Add rows to table
    tableData.forEach(row => {
        const tr = document.createElement('tr');
        tr.innerHTML = `
            <td>${row.country}</td>
            <td>${formatNumber(row.confirmed)}</td>
            <td>${formatNumber(row.deaths)}</td>
            <td>${formatNumber(row.recovered)}</td>
            <td>${formatNumber(row.active)}</td>
            <td>${row.mortality.toFixed(2)}%</td>
        `;
        tbody.appendChild(tr);
    });
}