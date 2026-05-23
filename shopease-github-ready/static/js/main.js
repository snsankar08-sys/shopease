document.addEventListener("DOMContentLoaded", () => {
    const alerts = document.querySelectorAll("[data-auto-dismiss]");
    alerts.forEach((alert) => {
        setTimeout(() => {
            const bootstrapAlert = bootstrap.Alert.getOrCreateInstance(alert);
            bootstrapAlert.close();
        }, 5000);
    });

    document.querySelectorAll(".quantity-control").forEach((control) => {
        const input = control.querySelector("input[type='number']");
        const decrease = control.querySelector("[data-quantity-action='decrease']");
        const increase = control.querySelector("[data-quantity-action='increase']");

        if (!input || !decrease || !increase) {
            return;
        }

        const clamp = (value) => {
            const min = Number(input.min || 1);
            const max = Number(input.max || value);
            return Math.max(min, Math.min(max, value));
        };

        decrease.addEventListener("click", () => {
            input.value = clamp(Number(input.value || 1) - 1);
        });

        increase.addEventListener("click", () => {
            input.value = clamp(Number(input.value || 1) + 1);
        });
    });
});
