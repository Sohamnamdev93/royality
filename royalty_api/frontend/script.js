const API_URL = "http://127.0.0.1:5000";

// -----------------------------
// Load all authors
// -----------------------------
function loadAuthors() {
    fetch(`${API_URL}/authors`)
        .then(res => res.json())
        .then(data => {
            const table = document.getElementById("authorsTable");
            table.innerHTML = "";

            data.forEach(author => {
                const row = `
                    <tr>
                        <td>${author.id}</td>
                        <td>${author.name}</td>
                        <td>${author.total_earnings}</td>
                        <td>${author.current_balance}</td>
                    </tr>
                `;
                table.innerHTML += row;
            });
        });
}

// -----------------------------
// Load single author details
// -----------------------------
function loadAuthorDetails() {
    const authorId = document.getElementById("authorIdInput").value;

    fetch(`${API_URL}/authors/${authorId}`)
        .then(res => res.json())
        .then(data => {
            document.getElementById("authorDetails").textContent =
                JSON.stringify(data, null, 2);
        });
}

// -----------------------------
// Create withdrawal
// -----------------------------
function createWithdrawal() {
    const authorId = document.getElementById("withdrawAuthorId").value;
    const amount = document.getElementById("withdrawAmount").value;

    fetch(`${API_URL}/withdrawals`, {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({
            author_id: Number(authorId),
            amount: Number(amount)
        })
    })
        .then(res => res.json())
        .then(data => {
            document.getElementById("withdrawResult").textContent =
                JSON.stringify(data, null, 2);
        });
}