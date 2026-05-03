function addTask() {
    fetch('/add_task', {
        method: 'POST',
        headers: {'Content-Type':'application/json'},
        body: JSON.stringify({
            task: document.getElementById('taskInput').value,
            priority: document.getElementById('priorityInput').value,
            deadline: document.getElementById('deadlineInput').value
        })
    }).then(()=>location.reload());
}

function completeTask(id) {
    fetch('/complete_task/' + id, {method:'POST'})
        .then(()=>location.reload());
}

function deleteTask(id) {
    fetch('/delete_task/' + id, {method:'DELETE'})
        .then(()=>location.reload());
}