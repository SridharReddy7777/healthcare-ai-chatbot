
import streamlit as st
import pandas as pd
import plotly.express as px

from numbers import Number

from database.analytics import (
    claims_overview,
    top_providers,
    monthly_claims,
    claim_status_summary,
    payment_reconciliation
)

from agents.analytics_agent import AnalyticsAgent


# =====================================================
# PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="Healthcare Claims AI Assistant",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)


# =====================================================
# CUSTOM STYLING
# =====================================================

st.markdown("""
<style>
    .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
    }

    div[data-testid="stMetric"] {
        background-color: rgba(128, 128, 128, 0.08);
        border: 1px solid rgba(128, 128, 128, 0.2);
        padding: 15px;
        border-radius: 10px;
    }
</style>
""", unsafe_allow_html=True)


# =====================================================
# APPLICATION HEADER
# =====================================================

st.title("🏥 Healthcare Claims AI Assistant")

st.caption(
    "Intelligent Healthcare Analytics | "
    "Python • DuckDB • Ollama • Streamlit"
)

st.divider()


# =====================================================
# KPI DASHBOARD
# =====================================================

try:

    overview = claims_overview().iloc[0]

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total Claims",
        f"{overview['total_claims']:,.0f}"
    )

    col2.metric(
        "Unique Patients",
        f"{overview['patients']:,.0f}"
    )

    col3.metric(
        "Total Providers",
        f"{overview['providers']:,.0f}"
    )

    col4.metric(
        "Total Payments",
        f"${overview['total_payments']:,.2f}"
    )

except Exception as error:

    st.warning(
        f"Unable to load dashboard metrics: {error}"
    )

st.divider()


# =====================================================
# STANDARD ANALYTICS REPORTS
# =====================================================

REPORTS = {
    "overview": claims_overview,
    "providers": top_providers,
    "monthly": monthly_claims,
    "status": claim_status_summary,
    "reconciliation": payment_reconciliation
}


# =====================================================
# STANDARD QUESTION CLASSIFICATION
# =====================================================

def identify_intent(question):

    question = question.lower()

    if any(word in question for word in [
        "reconcile",
        "reconciliation",
        "difference",
        "balanced"
    ]):
        return "reconciliation"

    elif any(word in question for word in [
        "provider",
        "hospital",
        "physician"
    ]):
        return "providers"

    elif any(word in question for word in [
        "monthly",
        "month",
        "trend",
        "historical"
    ]):
        return "monthly"

    elif any(word in question for word in [
        "status",
        "denied",
        "pending"
    ]):
        return "status"

    return "overview"


# =====================================================
# STANDARD ANALYTICS RESPONSE
# =====================================================

def generate_response(question):

    intent = identify_intent(question)

    df = REPORTS[intent]()

    if df.empty:

        return {
            "content": "No matching records were found.",
            "data": df,
            "intent": intent
        }

    if intent == "overview":

        row = df.iloc[0]

        response = (
            "### Healthcare Claims Overview\n\n"
            f"- **Total claims:** "
            f"{row['total_claims']:,.0f}\n"
            f"- **Unique patients:** "
            f"{row['patients']:,.0f}\n"
            f"- **Total providers:** "
            f"{row['providers']:,.0f}\n"
            f"- **Total charges:** "
            f"${row['total_charges']:,.2f}\n"
            f"- **Total payments:** "
            f"${row['total_payments']:,.2f}\n"
            f"- **Average claim amount:** "
            f"${row['avg_claim_amount']:,.2f}\n"
            f"- **Outstanding amount:** "
            f"${row['outstanding_amount']:,.2f}"
        )

    elif intent == "providers":

        response = (
            "### Top Providers by Total Charges\n\n"
            "Healthcare providers ranked by "
            "their total claim charges."
        )

    elif intent == "monthly":

        response = (
            "### Monthly Claims Analysis\n\n"
            "Historical claim volumes "
            "and financial trends."
        )

    elif intent == "status":

        response = (
            "### Claim Status Summary\n\n"
            "Claims grouped by their primary status."
        )

    elif intent == "reconciliation":

        row = df.iloc[0]

        difference = float(
            row["charge_payment_difference"]
        )

        result = (
            "Aggregate charges and payments are balanced."
            if abs(difference) < 0.005
            else "A difference requires investigation."
        )

        response = (
            "### Payment Reconciliation\n\n"
            f"- **Total charges:** "
            f"${row['total_charges']:,.2f}\n"
            f"- **Total payments:** "
            f"${row['total_payments']:,.2f}\n"
            f"- **Total adjustments:** "
            f"${row['total_adjustments']:,.2f}\n"
            f"- **Difference:** "
            f"${difference:,.2f}\n\n"
            f"**Result:** {result}"
        )

    return {
        "content": response,
        "data": df,
        "intent": intent
    }


# =====================================================
# INITIALIZE LOCAL AI AGENT
# =====================================================

@st.cache_resource
def get_ai_agent():

    return AnalyticsAgent()


# =====================================================
# FORMAT ANALYTICAL VALUES
# =====================================================

def format_value(column, value):

    if pd.isna(value):
        return "Not available"

    if isinstance(value, Number):

        column_lower = column.lower()

        financial_keywords = [
            "payment",
            "charge",
            "amount",
            "outstanding",
            "adjustment",
            "cost",
            "revenue"
        ]

        if any(
            word in column_lower
            for word in financial_keywords
        ) and "count" not in column_lower:

            return f"${value:,.2f}"

        if float(value).is_integer():

            return f"{value:,.0f}"

        return f"{value:,.2f}"

    return str(value)


# =====================================================
# AI ANALYTICS RESPONSE
# =====================================================

def generate_ai_response(question):

    agent = get_ai_agent()

    result = agent.ask(question)

    df = result["data"]

    response = (
        "### AI Analytics Results\n\n"
        f"Retrieved **{result['row_count']:,}** "
        "record(s) from the healthcare claims database."
    )

    if df.empty:

        response += (
            "\n\nNo matching records were found."
        )

    elif len(df) == 1:

        response += "\n\n### Key Findings\n"

        for column in df.columns:

            value = df.iloc[0][column]

            label = column.replace(
                "_", " "
            ).title()

            formatted_value = format_value(
                column,
                value
            )

            response += (
                f"\n- **{label}:** "
                f"{formatted_value}"
            )

    elif len(df) > 1:

        response += (
            "\n\nReview the results table "
            "and available visualizations below."
        )

    response += (
        "\n\n*AI-generated queries may contain errors "
        "or return incomplete results. "
        "Review the SQL before relying on the answer.*"
    )

    return {
        "content": response,
        "data": df,
        "intent": "ai",
        "sql": result["sql"]
    }


# =====================================================
# AUTOMATIC AI CHART GENERATION
# =====================================================

def generate_ai_chart(df):

    if df is None or len(df) < 2:

        return None

    numeric_columns = df.select_dtypes(
        include="number"
    ).columns.tolist()

    category_columns = [
        column
        for column in df.columns
        if column not in numeric_columns
    ]

    if not numeric_columns or not category_columns:

        return None

    x_column = category_columns[0]

    y_column = numeric_columns[0]

    date_keywords = [
        "month",
        "date",
        "year",
        "period"
    ]

    if (
        pd.api.types.is_datetime64_any_dtype(
            df[x_column]
        )
        or any(
            word in x_column.lower()
            for word in date_keywords
        )
    ):

        return px.line(
            df.sort_values(x_column),
            x=x_column,
            y=y_column,
            markers=True,
            title="AI Generated Trend Analysis",
            template="plotly_dark"
        )

    chart_data = df.head(20)

    return px.bar(
        chart_data,
        x=x_column,
        y=y_column,
        color=y_column,
        title="AI Generated Analytics Chart",
        template="plotly_dark"
    )


# =====================================================
# DISPLAY CHAT MESSAGES AND CHARTS
# =====================================================

def display_message(message, index):

    with st.chat_message(message["role"]):

        st.markdown(message["content"])

        # Display AI-generated SQL
        if message.get("sql"):

            with st.expander(
                "🔍 View AI Generated SQL"
            ):

                st.code(
                    message["sql"],
                    language="sql"
                )

                st.success(
                    "SQL passed the current "
                    "read-only validation checks."
                )

        df = message.get("data")

        intent = message.get("intent")

        if df is not None:

            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True
            )

            if not df.empty:

                fig = None

                # Standard provider chart
                if intent == "providers":

                    fig = px.bar(
                        df,
                        x="provider_name",
                        y="total_charges",
                        color="total_charges",
                        title="Top Providers by Charges",
                        template="plotly_dark"
                    )

                # Standard monthly trend chart
                elif intent == "monthly":

                    fig = px.line(
                        df,
                        x="claim_month",
                        y="total_claims",
                        markers=True,
                        title="Monthly Healthcare Claims",
                        template="plotly_dark"
                    )

                # Standard status chart
                elif intent == "status":

                    fig = px.pie(
                        df,
                        names="primary_status",
                        values="total_claims",
                        title="Claim Status Distribution",
                        hole=0.4,
                        template="plotly_dark"
                    )

                # Automatic AI chart
                elif intent == "ai":

                    fig = generate_ai_chart(df)

                if fig is not None:

                    st.plotly_chart(
                        fig,
                        use_container_width=True,
                        key=f"chart_{index}"
                    )

            # CSV download
            st.download_button(
                label="📥 Download Results as CSV",
                data=df.to_csv(index=False),
                file_name=f"{intent}_results.csv",
                mime="text/csv",
                key=f"download_{index}"
            )


# =====================================================
# INITIALIZE CHAT HISTORY
# =====================================================

def welcome_message():

    return {
        "role": "assistant",
        "content": (
            "### Welcome to Healthcare Claims AI Assistant!\n\n"
            "I can help you analyze healthcare claims "
            "using standard reports or local AI.\n\n"
            "You can ask me about:\n\n"
            "- Healthcare claim volumes\n"
            "- Patient and provider analytics\n"
            "- Claim payments and charges\n"
            "- Monthly trends\n"
            "- Claim status distribution\n"
            "- Payment reconciliation\n\n"
            "**Select an analytics mode from the sidebar "
            "and start asking questions.**"
        )
    }


if "messages" not in st.session_state:

    st.session_state.messages = [
        welcome_message()
    ]


# =====================================================
# SIDEBAR
# =====================================================

with st.sidebar:

    st.header("🏥 Analytics Assistant")

    st.success("Read-only database mode")

    analytics_mode = st.radio(
        "Select Analytics Mode",
        [
            "Standard Analytics",
            "AI Analytics"
        ],
        index=1
    )

    if analytics_mode == "AI Analytics":

        st.info(
            "🤖 Local AI: Qwen2.5-Coder 1.5B"
        )

        if st.button(
            "Check AI Connection",
            use_container_width=True
        ):

            try:

                connected = (
                    get_ai_agent()
                    .sql_agent
                    .llm
                    .check_connection()
                )

                if connected:

                    st.success(
                        "Ollama model is available."
                    )

                else:

                    st.error(
                        "Required AI model was not found."
                    )

            except Exception:

                st.error(
                    "Unable to connect to Ollama. "
                    "Make sure Ollama is running."
                )

    else:

        st.info(
            "📊 Predefined Healthcare Reports"
        )

    st.divider()

    st.subheader("Suggested Questions")

    if analytics_mode == "AI Analytics":

        questions = [
            "How many healthcare claims are there?",
            "What is the total claim payment amount?",
            "How many unique patients are there?",
            "Show the top 5 providers by total charges.",
            "Show monthly claim counts for 2020.",
            "Show claim counts grouped by primary status.",
            "What is the average claim charge?",
            "Show total outstanding claim amounts."
        ]

    else:

        questions = [
            "Show healthcare claims overview",
            "Show me the top 10 providers",
            "Show monthly claims trends",
            "Show claim status summary",
            "Reconcile charges and payments"
        ]

    selected_question = None

    for i, question in enumerate(questions):

        if st.button(
            question,
            key=f"question_{analytics_mode}_{i}",
            use_container_width=True
        ):

            selected_question = question

    st.divider()

    if st.button(
        "🗑️ Clear Chat History",
        use_container_width=True
    ):

        st.session_state.messages = [
            welcome_message()
        ]

        st.rerun()

    st.divider()

    st.subheader("System Information")

    st.caption("Dataset: Synthetic Healthcare Claims")

    st.caption("Database: DuckDB")

    st.caption("AI Runtime: Ollama")

    st.caption("Model: Qwen2.5-Coder 1.5B")

    st.caption(f"Mode: {analytics_mode}")

    st.caption("AI queries: Restricted SELECT operations")

    st.caption("Local inference: No API charges")

    st.warning(
        "Portfolio demonstration only. "
        "Do not use real patient information."
    )


# =====================================================
# DISPLAY CHAT HISTORY
# =====================================================

for index, message in enumerate(
    st.session_state.messages
):

    display_message(
        message,
        index
    )


# =====================================================
# ACCEPT USER INPUT
# =====================================================

typed_question = st.chat_input(
    "Ask anything about healthcare claims..."
)

prompt = selected_question or typed_question


# =====================================================
# PROCESS USER QUESTION
# =====================================================

if prompt:

    user_message = {
        "role": "user",
        "content": prompt
    }

    st.session_state.messages.append(
        user_message
    )

    display_message(
        user_message,
        len(st.session_state.messages) - 1
    )

    try:

        with st.spinner(
            "Generating and analyzing healthcare data..."
        ):

            if analytics_mode == "AI Analytics":

                result = generate_ai_response(
                    prompt
                )

            else:

                result = generate_response(
                    prompt
                )

            assistant_message = {
                "role": "assistant",
                **result
            }

    except Exception as error:

        assistant_message = {
            "role": "assistant",
            "content": (
                "### Unable to retrieve analytics\n\n"
                "The request could not be processed "
                "successfully.\n\n"
                f"**Error:** {error}\n\n"
                "Try rephrasing your question or switch "
                "to Standard Analytics mode."
            )
        }

    st.session_state.messages.append(
        assistant_message
    )

    display_message(
        assistant_message,
        len(st.session_state.messages) - 1
    )
