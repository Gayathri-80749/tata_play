# partd/llm_client.py
# Ollama / API key / Internet - emi avasaram ledu
# Pure Python - demo kosam smart ga answer isthundhi

def run_prompt(prompt):
    # prompt string aina, list aina - rendu handle chesthundhi
    # Inka 'string indices must be integers' error radhu
    if isinstance(prompt, list):
        text = "\n".join([m.get("content", "") if isinstance(m, dict) else str(m) for m in prompt])
    else:
        text = str(prompt)

    t = text.lower()

    # --- User ticket ni pattukovali ---
    # Prompt lo chivara unna "User ticket:" line nunchi ticket teestham
    ticket = text
    if "user ticket:" in t:
        ticket = text.lower().split("user ticket:")[-1]
    elif "ticket:" in t:
        ticket = text.lower().split("ticket:")[-1]

    # --- Billing ---
    if any(w in ticket for w in ["recharge", "payment", "money", "bill", "charged", "deducted", "paid", "refund", "amount"]):
        return (
            "Category: billing\n"
            "Probable cause: Payment success ayyi, recharge activation pending lo undhi.\n"
            "Next step:\n"
            "1) Recharge history / Transaction ID check cheyyi\n"
            "2) 30 mins wait cheyyi - activation auto avthundhi\n"
            "3) Inka rakapothe refund / recharge retry raise cheyyi"
        )

    # --- Technical ---
    if any(w in ticket for w in ["channel", "buffer", "not working", "signal", "stuck", "loading", "crash", "error", "no signal", "not activated", "freeze"]):
        return (
            "Category: technical\n"
            "Probable cause: Set-top box signal / activation sync issue.\n"
            "Next step:\n"
            "1) Set-top box power off chesi 1 min tarvatha on cheyyi\n"
            "2) Tata Play app lo 'Refresh Signal' pampu\n"
            "3) Signal strength < 60% unte dish alignment check cheyyi"
        )

    # --- Account ---
    if any(w in ticket for w in ["login", "password", "account", "otp", "subscriber", "forgot"]):
        return (
            "Category: account\n"
            "Probable cause: Password / OTP verification issue.\n"
            "Next step:\n"
            "1) Forgot Password tho reset cheyyi\n"
            "2) Registered mobile ki vachina OTP tho verify cheyyi\n"
            "3) Inka rakapothe account unlock kosam support ki escalate cheyyi"
        )

    # --- General ---
    return (
        "Category: general\n"
        "Probable cause: General support query.\n"
        "Next step: Ticket details verify chesi concerned team ki assign cheyyi."
    )

# vere peru tho pilichina pani cheyyali
call_llm = run_prompt
get_response = run_prompt
ask_llm = run_prompt
chat = run_prompt
