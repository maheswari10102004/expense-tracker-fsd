document.addEventListener('DOMContentLoaded', () => {

    // Animate expense cards on load
    const cards = document.querySelectorAll('.expense-card');
    cards.forEach((card, i) => {
        setTimeout(() => card.classList.add('visible'), i * 150);
    });

    // Expense chart setup
    const ctx = document.getElementById('expenseChart');
    if (ctx) {
        const labels = JSON.parse(ctx.dataset.labels);
        const data = JSON.parse(ctx.dataset.values);

        new Chart(ctx, {
            type: 'pie',
            data: {
                labels: labels,
                datasets: [{
                    label: 'Expenses by Category',
                    data: data,
                    backgroundColor: [
                        '#FF6384',
                        '#36A2EB',
                        '#FFCE56',
                        '#4BC0C0',
                        '#9966FF',
                        '#FF9F40'
                    ],
                    hoverOffset: 10
                }]
            },
            options: {
                responsive: true,
                plugins: {
                    legend: {
                        position: 'bottom',
                        labels: { color: '#333', font: { size: 14 } }
                    },
                    title: {
                        display: true,
                        text: 'Expense Distribution',
                        color: '#111',
                        font: { size: 18, weight: 'bold' }
                    }
                }
            }
        });
    }

    // Filter logic
    const filterSelect = document.querySelector('#filterCategory');
    const expenseRows = document.querySelectorAll('.expense-row');

    if (filterSelect) {
        filterSelect.addEventListener('change', () => {
            const selected = filterSelect.value;
            expenseRows.forEach(row => {
                if (selected === 'all' || row.dataset.category === selected) {
                    row.style.display = '';
                } else {
                    row.style.display = 'none';
                }
            });
        });
    }
});
