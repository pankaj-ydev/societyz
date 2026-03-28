let originalAddress = "";

// Toggle Verify Button for Room No.
function toggleVerifyButton(input) {
    const verifyBtn = document.getElementById('btnVerifyRoom');
    const verifiedIcon = document.getElementById('iconVerified');
    const invalidIcon = document.getElementById('iconInvalid');
    const createBtn = document.getElementById('btnCreateAccount');

    verifiedIcon.classList.add('d-none');
    invalidIcon.classList.add('d-none');
    createBtn.disabled = true;

    if (input.value.trim() !== "") {
        verifyBtn.classList.remove('d-none');
    } else {
        verifyBtn.classList.add('d-none');
    }
}

// Verify Room No.
async function verifyRoomNumber() {
    const roomInput = document.getElementById('inputRoomNo').value.trim();
    const verifyBtn = document.getElementById('btnVerifyRoom');
    const verifiedIcon = document.getElementById('iconVerified');
    const invalidIcon = document.getElementById('iconInvalid');
    const createBtn = document.getElementById('btnCreateAccount');
    const feedback = document.getElementById('roomFeedback');
    const divTotalMember = document.getElementById('divTotalMember');
    const inputTotalMember = document.getElementById('inputTotalMember');

    const normalized = roomInput.replace(/\s+/g, '').toUpperCase();
    const match = normalized.match(/^([ABC])-(\d{1,3})$/);

    if (match) {
        verifyBtn.classList.add('d-none');
        verifiedIcon.classList.remove('d-none');
        invalidIcon.classList.add('d-none');
        
        // Fetch room info via AJAX
        try {
            const resp = await fetch(`/verify-room-signup/?room=${normalized}`);
            const data = await resp.json();
            
            if (data.exists) {
                // Occupied room: hide Total Members input
                divTotalMember.classList.add('d-none');
                inputTotalMember.value = "1"; // Just give it a fallback value since it's hidden
                inputTotalMember.removeAttribute('required');
                
                feedback.textContent = `Room head: ${data.head_name}. Members: ${data.joined}/${data.total} joined.`;
                
                if (data.joined >= data.total) {
                    feedback.textContent += " Enrollment is full for this room!";
                    feedback.classList.remove('text-primary');
                    feedback.classList.add('text-danger');
                    createBtn.disabled = true;
                } else {
                    feedback.classList.remove('text-danger');
                    feedback.classList.add('text-primary');
                    createBtn.disabled = false;
                }
            } else {
                // New room: require Total Members
                divTotalMember.classList.remove('d-none');
                inputTotalMember.value = "";
                inputTotalMember.setAttribute('required', 'required');
                feedback.textContent = `You are registering as the first member of ${normalized}. Please set the total family member limit below.`;
                feedback.classList.remove('text-danger');
                feedback.classList.add('text-primary');
                createBtn.disabled = false;
            }
        } catch(e) {
            console.error('Room verification failed', e);
            createBtn.disabled = false;
        }

    } else {
        verifyBtn.classList.remove('d-none');
        verifiedIcon.classList.add('d-none');
        invalidIcon.classList.remove('d-none');
        createBtn.disabled = true;
        if(feedback) {
            feedback.textContent = "Invalid format! Use (e.g., A-102).";
            feedback.classList.remove('text-primary');
            feedback.classList.add('text-danger');
        }
    }
}
