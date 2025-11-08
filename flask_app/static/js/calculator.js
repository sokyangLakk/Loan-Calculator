// In your calculator.html - update the calculateLoan function
async function calculateLoan() {
    const loanAmount = parseFloat(document.getElementById('loanAmount').value);
    const interestRate = parseFloat(document.getElementById('interestRate').value);
    let repaymentTerm = parseInt(document.getElementById('repaymentTerm').value);
    const termType = document.querySelector('input[name="termType"]:checked').value;

    // Convert years to months
    if (termType === 'years') {
        repaymentTerm = repaymentTerm * 12;
    }

    try {
        const response = await fetch('/calculate', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                loan_amount: loanAmount,
                interest_rate: interestRate,
                loan_term: repaymentTerm
            })
        });

        const data = await response.json();

        if (response.ok && data.success) {
            // Update summary
            document.getElementById('periodicPayment').textContent = `$${data.data.monthly_payment.toFixed(2)}`;
            document.getElementById('totalInterest').textContent = `$${data.data.total_interest.toFixed(2)}`;
            document.getElementById('totalPayment').textContent = `$${data.data.total_payment.toFixed(2)}`;

            // Show results
            document.getElementById('resultsSection').style.display = 'block';

            // Generate schedule table using data from backend
            generateScheduleTable(data.schedule);
        } else {
            alert('Error: ' + (data.error || 'Failed to calculate loan'));
        }
    } catch (error) {
        console.error('Error:', error);
        alert('An error occurred. Please try again.');
    }
}

function generateScheduleTable(scheduleData) {
    const scheduleBody = document.getElementById('scheduleBody');
    scheduleBody.innerHTML = '';

    scheduleData.forEach(row => {
        const tr = document.createElement('tr');
        tr.innerHTML = `
            <td class="period-col">${row.period}</td>
            <td>$${row.payment.toFixed(2)}</td>
            <td>$${row.principal.toFixed(2)}</td>
            <td>$${row.interest.toFixed(2)}</td>
            <td>$${row.remaining_balance.toFixed(2)}</td>
        `;
        scheduleBody.appendChild(tr);
    });
}
