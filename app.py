import os
import csv
import pandas as pd
import streamlit as st
from dotenv import load_dotenv
import plotly.express as px  

from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.pydantic_v1 import BaseModel, Field
from typing import List

load_dotenv()

GROQ_API_KEY = os.environ.get("GROQ_API_KEY")
CSV_FILE = 'call_analysis.csv'

# Page setup
st.set_page_config(
    page_title="Advanced Call Analyzer",
    layout="wide",
    initial_sidebar_state="auto"
)

class CallAnalysis(BaseModel):
    """Data structure for a customer call analysis."""
    summary: str = Field(description="A concise summary of the conversation in 2-3 sentences.")
    sentiment: str = Field(description="The customer's overall sentiment, must be one of: 'positive', 'neutral', 'negative'.")
    call_reason: str = Field(description="The primary reason for the customer's call.")
    action_items: List[str] = Field(description="A list of clear, actionable items for the support agent.")

def get_langchain_analyzer():
    """Initializes and returns a LangChain chain for analysis."""
    try:
        llm = ChatGroq(
            temperature=0.2,
            model_name="llama-3.1-8b-instant",
            api_key=GROQ_API_KEY
        ).with_structured_output(CallAnalysis)

        system_prompt = (
            "You are an expert conversation analyst. Your task is to analyze a customer call transcript. "
            "Extract the key information and format it according to the provided JSON schema. "
            "Ensure the sentiment is strictly one of 'positive', 'neutral', or 'negative'."
        )
        human_prompt = "Please analyze the following transcript:\n\n---\n{transcript}\n---"
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", system_prompt),
            ("human", human_prompt),
        ])
        
        return prompt | llm
    except Exception as e:
        st.error(f"Error initializing LangChain: {e}")
        return None

analyzer_chain = get_langchain_analyzer()

# Core functions
def analyze_transcript_with_langchain(transcript: str):
    """
    Analyzes the transcript using the pre-configured LangChain chain.
    """
    if not analyzer_chain:
        st.error("LangChain analyzer not initialized. Cannot perform analysis.")
        return None
    try:
        return analyzer_chain.invoke({"transcript": transcript})
    except Exception as e:
        st.error(f"An error occurred during LangChain analysis: {e}")
        return None

def save_to_csv(transcript, analysis_data: CallAnalysis):
    """
    Saves the analysis output to a CSV file, quoting all fields.
    """
    file_exists = os.path.isfile(CSV_FILE)
    try:
        with open(CSV_FILE, mode='a', newline='', encoding='utf-8') as file:
            header = ['Transcript', 'Summary', 'Sentiment', 'Call Reason', 'Action Items']
            writer = csv.writer(file, quoting=csv.QUOTE_ALL)
            if not file_exists:
                writer.writerow(header)
            
            action_items_str = ", ".join(analysis_data.action_items or [])
            
            writer.writerow([
                transcript, 
                analysis_data.summary, 
                analysis_data.sentiment,
                analysis_data.call_reason,
                action_items_str
            ])
        st.success(f"Successfully saved analysis to **{CSV_FILE}**")
    except IOError as e:
        st.error(f"Error saving to CSV file: {e}")


st.sidebar.title("Navigation")
page = st.sidebar.radio("Go to", ["Analyzer", "Dashboard"])

if page == "Analyzer":
    st.title("Advanced Call Analyzer")
    st.write(
        "This app uses LangChain and the Groq API to perform detailed analysis of customer call transcripts."
    )

    if not analyzer_chain:
        st.warning("Please configure your Groq API key in a `.env` file to proceed.")
    else:
        st.subheader("Analyze a New Transcript")
        
        transcript_text = st.text_area(
            "Enter the call transcript here:",
            height=150,
            placeholder="e.g., Hi, I was trying to book a slot yesterday but the payment failed..."
        )

        if st.button("Analyze Transcript", type="primary"):
            if transcript_text:
                with st.spinner("Analyzing with LangChain..."):
                    analysis_result = analyze_transcript_with_langchain(transcript_text)
                
                if analysis_result:
                    st.divider()
                    st.header("Analysis Results")
                    
                    col1, col2 = st.columns(2)
                    with col1:
                        st.metric("Sentiment", analysis_result.sentiment.capitalize())
                        st.info(f"**Call Reason:** {analysis_result.call_reason}")
                        with st.expander("Original Transcript"):
                            st.write(transcript_text)
                    
                    with col2:
                        st.subheader("Summary")
                        st.write(analysis_result.summary)
                        st.subheader("Suggested Action Items")
                        if analysis_result.action_items:
                            for item in analysis_result.action_items:
                                st.markdown(f"- {item}")
                        else:
                            st.write("No specific action items identified.")
                    
                    save_to_csv(transcript_text, analysis_result)
            else:
                st.warning("Please paste a transcript into the text area before analyzing.")

elif page == "Dashboard":
    st.title("Analysis Dashboard")
    st.header("Analysis History & Sentiment Visualization")

    if os.path.exists(CSV_FILE):
        try:
            # Handle potential CSV errors
            df = pd.read_csv(CSV_FILE)
            
            # Display sentiment pie chart
            st.subheader("Sentiment Distribution")
            sentiment_counts = df['Sentiment'].value_counts()
            
            if not sentiment_counts.empty:
                fig = px.pie(
                    values=sentiment_counts.values, 
                    names=sentiment_counts.index, 
                    title='Sentiment Breakdown',
                    color=sentiment_counts.index,
                    color_discrete_map={
                        'positive': '#4CAF50', # Green
                        'negative': '#F44336', # Red
                        'neutral': '#9E9E9E'  # Grey
                    }
                )
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.write("No sentiment data to display yet.")

            st.subheader("Full History")
            st.dataframe(df)
            
            csv_data = df.to_csv(index=False).encode('utf-8')
            st.download_button(
                label="Download History as CSV",
                data=csv_data,
                file_name='call_analysis_history.csv',
                mime='text/csv',
            )
        except pd.errors.ParserError:
            st.error(
                f"**Error reading `{CSV_FILE}`.** The file seems to be corrupted from previous runs. "
                f"**Please delete the file** and analyze a new transcript. A new, correctly formatted file will be created."
            )
    else:
        st.info("No analysis has been saved yet. Go to the 'Analyzer' page to process a transcript.")

