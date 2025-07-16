// Mobile Navigation Toggle
const hamburger = document.querySelector(".hamburger")
const navMenu = document.querySelector(".nav-menu")

if (hamburger && navMenu) {
  hamburger.addEventListener("click", () => {
    hamburger.classList.toggle("active")
    navMenu.classList.toggle("active")
  })

  // Close mobile menu when clicking on a link
  document.querySelectorAll(".nav-link").forEach((n) =>
    n.addEventListener("click", () => {
      hamburger.classList.remove("active")
      navMenu.classList.remove("active")
    }),
  )
}

// Smooth scrolling for anchor links
document.querySelectorAll('a[href^="#"]').forEach((anchor) => {
  anchor.addEventListener("click", function (e) {
    e.preventDefault()
    const target = document.querySelector(this.getAttribute("href"))
    if (target) {
      target.scrollIntoView({
        behavior: "smooth",
        block: "start",
      })
    }
  })
})

// Form validation and enhancement
function validateForm(form) {
  const requiredFields = form.querySelectorAll("[required]")
  let isValid = true

  requiredFields.forEach((field) => {
    if (!field.value.trim()) {
      field.style.borderColor = "#dc3545"
      isValid = false
    } else {
      field.style.borderColor = "#28a745"
    }
  })

  return isValid
}

// Password strength checker
function checkPasswordStrength(password) {
  const minLength = 8
  const hasUpperCase = /[A-Z]/.test(password)
  const hasLowerCase = /[a-z]/.test(password)
  const hasNumbers = /\d/.test(password)
  const hasSpecialChar = /[!@#$%^&*(),.?":{}|<>]/.test(password)

  let strength = 0
  if (password.length >= minLength) strength++
  if (hasUpperCase) strength++
  if (hasLowerCase) strength++
  if (hasNumbers) strength++
  if (hasSpecialChar) strength++

  return {
    score: strength,
    feedback: getPasswordFeedback(strength),
  }
}

function getPasswordFeedback(score) {
  switch (score) {
    case 0:
    case 1:
      return { text: "Very Weak", color: "#dc3545" }
    case 2:
      return { text: "Weak", color: "#fd7e14" }
    case 3:
      return { text: "Fair", color: "#ffc107" }
    case 4:
      return { text: "Good", color: "#20c997" }
    case 5:
      return { text: "Strong", color: "#28a745" }
    default:
      return { text: "", color: "" }
  }
}

// Real-time notifications (simulated)
function showNotification(message, type = "info") {
  const notification = document.createElement("div")
  notification.className = `notification notification-${type}`
  notification.innerHTML = `
        <div class="notification-content">
            <i class="fas fa-${getNotificationIcon(type)}"></i>
            <span>${message}</span>
            <button class="notification-close" onclick="this.parentElement.parentElement.remove()">
                <i class="fas fa-times"></i>
            </button>
        </div>
    `

  // Add styles
  notification.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        background: white;
        border-left: 4px solid ${getNotificationColor(type)};
        box-shadow: 0 4px 12px rgba(0,0,0,0.15);
        border-radius: 4px;
        padding: 16px;
        max-width: 400px;
        z-index: 10000;
        animation: slideIn 0.3s ease-out;
    `

  document.body.appendChild(notification)

  // Auto remove after 5 seconds
  setTimeout(() => {
    if (notification.parentElement) {
      notification.remove()
    }
  }, 5000)
}

function getNotificationIcon(type) {
  switch (type) {
    case "success":
      return "check-circle"
    case "error":
      return "exclamation-circle"
    case "warning":
      return "exclamation-triangle"
    default:
      return "info-circle"
  }
}

function getNotificationColor(type) {
  switch (type) {
    case "success":
      return "#28a745"
    case "error":
      return "#dc3545"
    case "warning":
      return "#ffc107"
    default:
      return "#17a2b8"
  }
}

// Appointment reminder system (simulated)
function checkAppointmentReminders() {
  // This would typically connect to your backend
  const upcomingAppointments = [
    {
      id: 1,
      patientName: "John Doe",
      date: "2024-01-15",
      time: "10:00",
      provider: "Dr. Sarah Johnson",
    },
  ]

  upcomingAppointments.forEach((appointment) => {
    const appointmentDate = new Date(`${appointment.date} ${appointment.time}`)
    const now = new Date()
    const timeDiff = appointmentDate.getTime() - now.getTime()
    const hoursDiff = timeDiff / (1000 * 3600)

    // Send reminder 24 hours before
    if (hoursDiff <= 24 && hoursDiff > 23) {
      sendAppointmentReminder(appointment)
    }
  })
}

function sendAppointmentReminder(appointment) {
  // Simulate sending SMS/Email notification
  console.log(
    `Sending reminder for appointment: ${appointment.patientName} with ${appointment.provider} on ${appointment.date} at ${appointment.time}`,
  )

  // In a real application, this would call your backend API
  // to send actual SMS/Email notifications
}

// Initialize reminder checking (in a real app, this would be handled by the backend)
setInterval(checkAppointmentReminders, 3600000) // Check every hour

// Dashboard utilities
function updateDashboardStats() {
  // This function would fetch real-time statistics from your backend
  // and update the dashboard cards
  console.log("Updating dashboard statistics...")
}

// Search functionality
function initializeSearch() {
  const searchInputs = document.querySelectorAll('input[type="text"][placeholder*="Search"]')

  searchInputs.forEach((input) => {
    input.addEventListener("input", function () {
      const searchTerm = this.value.toLowerCase()
      const table = this.closest(".dashboard-card").querySelector("table tbody")

      if (table) {
        const rows = table.querySelectorAll("tr")
        rows.forEach((row) => {
          const text = row.textContent.toLowerCase()
          row.style.display = text.includes(searchTerm) ? "" : "none"
        })
      }
    })
  })
}

// Initialize search when DOM is loaded
document.addEventListener("DOMContentLoaded", () => {
  initializeSearch()

  // Add CSS animations
  const style = document.createElement("style")
  style.textContent = `
        @keyframes slideIn {
            from {
                transform: translateX(100%);
                opacity: 0;
            }
            to {
                transform: translateX(0);
                opacity: 1;
            }
        }
        
        .notification-content {
            display: flex;
            align-items: center;
            gap: 10px;
        }
        
        .notification-close {
            background: none;
            border: none;
            cursor: pointer;
            margin-left: auto;
            opacity: 0.7;
        }
        
        .notification-close:hover {
            opacity: 1;
        }
    `
  document.head.appendChild(style)
})

// Export functions for use in other files
window.HospitalMS = {
  showNotification,
  validateForm,
  checkPasswordStrength,
  updateDashboardStats,
}
