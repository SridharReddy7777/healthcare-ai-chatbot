
import streamlit as st
import plotly.express as px

from database.analytics import (
    claims_overview,
    top_providers,
    monthly_claims,
    claim_status_summary,
    payment_reconciliation
)

# Page configuration
st.set_page_config(
    page_title="Healthcare AI Assistant",
    page_icon="🏥",
    layout="wide"
)

# Application header
st.title("🏥 Healthcare Claims Analytics Assistant")

st.caption(
    "Intelligent Healthcare Analytics | "
    "Python • DuckDB • Streamlit"
)

# Available analytics functions
REPORTS = {
    "overview": claims_overview,
    "providers": top_providers,
    "monthly": monthly_claims,
    "status": claim_status_summary,
    "reconciliation": payment_reconciliation
}

# Question routing
def identify_intent(question):

    question = question.lower()

    if any(word in question for word in [
        "reconcile", "reconciliation",
        "difference", "variance"
    ]):
        return "reconciliation"

    if any(word in question for word in [
        "top provider", "highest provider",
        "provider ranking", "by provider"
    ]):
        return "providers"

    if any(word in question for word in [
        "monthly", "trend", "by month",
        "over time"
    ]):
        return "monthly"

    if any(word in question for word in [
        "status", "denied", "pending",
        "approved", "rejected"
    ]):
        return "status"

    if any(word in question for word in [
        "claims", "patients", "providers",
        "charges", "payments", "overview",
        "summary", "outstanding", "average"
    ]):
        return "overview"

    return None


# Generate chatbot response
def generate_response(question):

    intent = identify_intent(question)

    if intent is None:
        return {
            "content": (
                "I can help you analyze healthcare "
                "claims, providers, monthly trends, "
                "claim status and payment reconciliation. "
                "Please try one of the suggested questions."
            ),
            "data": None,
            "intent": None
        }

    df = REPORTS[intent]()

    if df.empty:
        return {
            "content": "No records were found.",
            "data": None,
            "intent": None
        }

    if intent == "overview":

        row = df.iloc[0]

        response = (
            "### Healthcare Claims Overview\n\n"
            f"- **Total claims:** {row['total_claims']:,.0f}\n"
            f"- **Total patients:** {row['patients']:,.0f}\n"
            f"- **Total providers:** {row['providers']:,.0f}\n"
            f"- **Total charges:** ${row['total_charges']:,.2f}\n"
            f"- **Total payments:** ${row['total_payments']:,.2f}\n"
            f"- **Average claim:** ${row['avg_claim_amount']:,.2f}\n"
            f"- **Outstanding amount:** ${row['outstanding_amount']:,.2f}"
        )

    elif intent == "providers":

        response = (
            "### Top 10 Healthcare Providers\n\n"
            "Providers ranked by total claim charges."
        )

    elif intent == "monthly":

        response = (
            "### Monthly Claims Analysis\n\n"
            "Historical claim volumes and financial trends."
        )

    elif intent == "status":

        response = (
            "### Claim Status Summary\n\n"
            "Claims grouped by their primary status."
        )

    elif intent == "reconciliation":

        row = df.iloc[0]
        difference = float(row["charge_payment_difference"])

        result = (
            "Charges and payments are balanced."
            if abs(difference) < 0.005
            else "A difference requires investigation."
        )

        response = (
            "### Payment Reconciliation\n\n"
            f"- **Total charges:** ${row['total_charges']:,.2f}\n"
            f"- **Total payments:** ${row['total_payments']:,.2f}\n"
            f"- **Total adjustments:** ${row['total_adjustments']:,.2f}\n"
            f"- **Difference:** ${difference:,.2f}\n\n"
            f"**Result:** {result}"
        )

    return {
        "content": response,
        "data": df,
        "intent": intent
    }


# Display chatbot response and charts
def display_message(message, index):

    with st.chat_message(message["role"]):

        st.markdown(message["content"])

        df = message.get("data")
        intent = message.get("intent")

        if df is not None:

            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True
            )

            if intent == "providers":

                fig = px.bar(
                    df,
                    x="provider_name",
                    y="total_charges",
                    color="total_charges",
                    title="Top Providers by Charges"
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True,
                    key=f"providers_{index}"
                )

            elif intent == "monthly":

                fig = px.line(
                    df,
                    x="claim_month",
                    y="total_claims",
                    markers=True,
                    title="Monthly Healthcare Claims"
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True,
                    key=f"monthly_{index}"
                )

            elif intent == "status":

                fig = px.pie(
                    df,
                    names="primary_status",
                    values="total_claims",
                    title="Claim Status Distribution",
                    hole=0.4
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True,
                    key=f"status_{index}"
                )

            st.download_button(
                label="Download Results as CSV",
                data=df.to_csv(index=False),
                file_name=f"{intent}_results.csv",
                mime="text/csv",
                key=f"download_{index}"
            )


# Initialize chat history
if "messages" not in st.session_state:

    st.session_state.messages = [
        {
            "role": "assistant",
            "content": (
                "Hello! I am your Healthcare Claims "
                "Analytics Assistant. Ask me about claims, "
                "patients, providers, monthly trends "
                "or payment reconciliation."
            )
        }
    ]


# Sidebar
with st.sidebar:

    st.header("Analytics Assistant")

    st.success("Read-only database mode")

    st.subheader("Suggested Questions")

    questions = [
        "How many healthcare claims do we have?",
        "Show me the top 10 providers",
        "Show monthly claims trends",
        "Show claim status summary",
        "Reconcile charges and payments"
    ]

    selected_question = None

    for i, question in enumerate(questions):

        if st.button(
            question,
            key=f"question_{i}",
            use_container_width=True
        ):
            selected_question = question

    st.divider()

    if st.button(
        "Clear Chat History",
        use_container_width=True
    ):
        st.session_state.messages = []
        st.rerun()

    st.caption("Dataset: Synthetic Healthcare Claims")
    st.caption("Engine: DuckDB")
    st.caption("Mode: Rule-based analytics")


# Display previous messages
for index, message in enumerate(
    st.session_state.messages
):
    display_message(message, index)


# Accept user input
typed_question = st.chat_input(
    "Ask about healthcare claims..."
)

prompt = selected_question or typed_question

if prompt:

    user_message = {
        "role": "user",
        "content": prompt
    }

    st.session_state.messages.append(user_message)

    display_message(
        user_message,
        len(st.session_state.messages) - 1
    )

    try:

        with st.spinner("Analyzing healthcare data..."):

            result = generate_response(prompt)

            assistant_message = {
                "role": "assistant",
                **result
            }

    except Exception as error:

        assistant_message = {
            "role": "assistant",
            "content": (
                "Unable to retrieve analytics. "
                f"Error: {error}"
            )
        }

    st.session_state.messages.append(
        assistant_message
    )

    display_message(
        assistant_message,
        len(st.session_state.messages) - 1
    )
