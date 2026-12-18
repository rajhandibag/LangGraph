
import streamlit as st
import uuid

from Chatbot_with_Database_b import chatbot, retrieve_all_threads
from langchain_core.messages import HumanMessage


# ****************************************
# Utility Functions
# ****************************************

def generate_thread_id():
    return str(uuid.uuid4())


def add_thread(thread_id):
    if thread_id not in st.session_state['chat_threads']:
        st.session_state['chat_threads'].append(thread_id)


def load_conversation(thread_id):

    config = {
        'configurable': {
            'thread_id': thread_id
        }
    }

    state = chatbot.get_state(config)

    # Support either state key
    messages = state.values.get('message')

    if messages is None:
        messages = state.values.get('messages', [])

    return messages


def get_thread_title(thread_id):

    messages = load_conversation(thread_id)

    for msg in messages:
        if isinstance(msg, HumanMessage):
            title = msg.content.strip().replace('\n', ' ')
            return title[:35] + ('...' if len(title) > 35 else '')

    return "New Conversation"


def reset_chat():

    thread_id = generate_thread_id()

    st.session_state['thread_id'] = thread_id
    st.session_state['message_history'] = []

    add_thread(thread_id)


def switch_thread(thread_id):

    st.session_state['thread_id'] = thread_id

    messages = load_conversation(thread_id)

    temp_messages = []

    for msg in messages:

        if isinstance(msg, HumanMessage):
            role = 'user'
        else:
            role = 'assistant'

        temp_messages.append({
            'role': role,
            'content': msg.content
        })

    st.session_state['message_history'] = temp_messages


# ****************************************
# Session Setup
# ****************************************

if 'message_history' not in st.session_state:
    st.session_state['message_history'] = []

if 'thread_id' not in st.session_state:
    st.session_state['thread_id'] = generate_thread_id()

if 'chat_threads' not in st.session_state:
    st.session_state['chat_threads'] = [
        str(thread_id) for thread_id in retrieve_all_threads()
    ]

add_thread(st.session_state['thread_id'])


# ****************************************
# Sidebar UI
# ****************************************

st.sidebar.title('LangGraph Chatbot')

if st.sidebar.button('➕ New Chat', use_container_width=True):
    reset_chat()
    st.rerun()

st.sidebar.header('My Conversations')

for thread_id in st.session_state['chat_threads'][::-1]:

    try:
        title = get_thread_title(thread_id)
    except Exception:
        title = "New Conversation"

    if st.sidebar.button(
        title,
        key=f"thread_{thread_id}",
        use_container_width=True
    ):

        switch_thread(thread_id)
        st.rerun()


# ****************************************
# Main Chat UI
# ****************************************

st.title('AI Chatbot')

# Display previous messages

for message in st.session_state['message_history']:

    with st.chat_message(message['role']):
        st.write(message['content'])


# ****************************************
# User Input
# ****************************************

user_input = st.chat_input('Type your message here...')

if user_input:

    thread_id = st.session_state['thread_id']

    # Display user message

    st.session_state['message_history'].append({
        'role': 'user',
        'content': user_input
    })

    with st.chat_message('user'):
        st.write(user_input)


    # LangGraph configuration

    CONFIG = {
        'configurable': {
            'thread_id': thread_id
        },
        'metadata': {
            'thread_id': thread_id
        },
        'run_name': 'chat_turn'
    }


    # Generate AI response

    with st.chat_message('assistant'):

        ai_message = st.write_stream(
            message_chunk.content
            for message_chunk, metadata in chatbot.stream(
                {
                    'message': [
                        HumanMessage(content=user_input)
                    ]
                },
                config=CONFIG,
                stream_mode='messages'
            )
        )


    # Save assistant response in Streamlit history

    st.session_state['message_history'].append({
        'role': 'assistant',
        'content': ai_message
    })

    # Refresh sidebar to show updated conversation title
   
