from flask import Flask, request, jsonify, send_from_directory
import os,openai
from dotenv import load_dotenv

# Charger les variables d'environnement
load_dotenv()

app = Flask(__name__)

openai.api_type = "azure"
openai.api_key = os.getenv("AZURE_OPENAI_KEY")
openai.azure_endpoint = os.getenv("AZURE_OPENAI_ENDPOINT")
openai.api_version = os.getenv("AZURE_OPENAI_VERSION")
deployment_name = os.getenv("AZURE_OPENAI_DEPLOYMENT")

# Route pour servir la page principale
@app.route("/")
def home():
    return """
    <!DOCTYPE html>
    <html lang="fr">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Chatbot avec OpenAI</title>
        <style>
            * {
                margin: 0;
                padding: 0;
                box-sizing: border-box;
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            }

            body {
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                min-height: 100vh;
                display: flex;
                justify-content: center;
                align-items: center;
                padding: 20px;
            }

            .chat-container {
                width: 100%;
                max-width: 900px;
                height: 85vh;
                background: white;
                border-radius: 20px;
                box-shadow: 0 15px 40px rgba(0, 0, 0, 0.25);
                display: flex;
                flex-direction: column;
                overflow: hidden;
            }

            .chat-header {
                background: linear-gradient(135deg, #4a6cf7, #6a11cb);
                color: white;
                padding: 25px;
                text-align: center;
                position: relative;
                overflow: hidden;
            }

            .chat-header::before {
                content: '';
                position: absolute;
                top: -50%;
                left: -50%;
                width: 200%;
                height: 200%;
                background: radial-gradient(circle, rgba(255,255,255,0.1) 1px, transparent 1px);
                background-size: 10px 10px;
                animation: float 20s linear infinite;
            }

            @keyframes float {
                0% { transform: translate(0, 0) rotate(0deg); }
                100% { transform: translate(-10px, -10px) rotate(360deg); }
            }

            .chat-header h1 {
                font-size: 2.2rem;
                margin-bottom: 8px;
                font-weight: 700;
                position: relative;
                z-index: 1;
            }

            .chat-header p {
                opacity: 0.9;
                font-size: 1rem;
                position: relative;
                z-index: 1;
            }

            .chat-messages {
                flex: 1;
                padding: 25px;
                overflow-y: auto;
                display: flex;
                flex-direction: column;
                gap: 20px;
                background: #f8f9fa;
            }

            .message {
                max-width: 75%;
                padding: 16px 20px;
                border-radius: 20px;
                line-height: 1.5;
                animation: fadeInUp 0.4s ease;
                box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
                position: relative;
                word-wrap: break-word;
            }

            @keyframes fadeInUp {
                from {
                    opacity: 0;
                    transform: translateY(15px);
                }
                to {
                    opacity: 1;
                    transform: translateY(0);
                }
            }

            .user-message {
                background: linear-gradient(135deg, #4a6cf7, #6a11cb);
                color: white;
                align-self: flex-end;
                border-bottom-right-radius: 6px;
            }

            .bot-message {
                background: white;
                color: #333;
                align-self: flex-start;
                border-bottom-left-radius: 6px;
                border: 1px solid #e9ecef;
            }

            .message-time {
                font-size: 0.75rem;
                opacity: 0.7;
                margin-top: 8px;
                text-align: right;
            }

            .chat-input-container {
                padding: 20px 25px;
                border-top: 1px solid #e9ecef;
                display: flex;
                gap: 15px;
                align-items: center;
                background: white;
            }

            .chat-input {
                flex: 1;
                padding: 16px 20px;
                border: 2px solid #e9ecef;
                border-radius: 25px;
                outline: none;
                font-size: 1rem;
                transition: all 0.3s ease;
                background: #f8f9fa;
            }

            .chat-input:focus {
                border-color: #4a6cf7;
                background: white;
                box-shadow: 0 0 0 3px rgba(74, 108, 247, 0.1);
            }

            .send-button {
                background: linear-gradient(135deg, #4a6cf7, #6a11cb);
                color: white;
                border: none;
                border-radius: 50%;
                width: 55px;
                height: 55px;
                cursor: pointer;
                display: flex;
                justify-content: center;
                align-items: center;
                transition: all 0.3s ease;
                box-shadow: 0 4px 15px rgba(74, 108, 247, 0.3);
            }

            .send-button:hover {
                transform: translateY(-2px);
                box-shadow: 0 6px 20px rgba(74, 108, 247, 0.4);
            }

            .send-button:active {
                transform: translateY(0);
            }

            .send-button:disabled {
                background: #adb5bd;
                transform: none;
                box-shadow: none;
                cursor: not-allowed;
            }

            .typing-indicator {
                display: none;
                align-self: flex-start;
                background: white;
                padding: 16px 20px;
                border-radius: 20px;
                border-bottom-left-radius: 6px;
                color: #666;
                font-style: italic;
                border: 1px solid #e9ecef;
                box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
            }

            .typing-dots {
                display: inline-block;
            }

            .typing-dots span {
                animation: typing 1.4s infinite;
                display: inline-block;
            }

            .typing-dots span:nth-child(2) {
                animation-delay: 0.2s;
            }

            .typing-dots span:nth-child(3) {
                animation-delay: 0.4s;
            }

            @keyframes typing {
                0%, 60%, 100% { transform: translateY(0); }
                30% { transform: translateY(-5px); }
            }

            .error-message {
                background: #ffe6e6;
                color: #d63031;
                padding: 12px 20px;
                border-radius: 10px;
                margin: 15px 25px;
                text-align: center;
                display: none;
                border-left: 4px solid #d63031;
                animation: shake 0.5s ease;
            }

            @keyframes shake {
                0%, 100% { transform: translateX(0); }
                25% { transform: translateX(-5px); }
                75% { transform: translateX(5px); }
            }

            .welcome-message {
                text-align: center;
                padding: 20px;
                color: #666;
                font-style: italic;
            }

            .chat-messages::-webkit-scrollbar {
                width: 6px;
            }

            .chat-messages::-webkit-scrollbar-track {
                background: #f1f1f1;
                border-radius: 10px;
            }

            .chat-messages::-webkit-scrollbar-thumb {
                background: #c5c5c5;
                border-radius: 10px;
            }

            .chat-messages::-webkit-scrollbar-thumb:hover {
                background: #a5a5a5;
            }

            @media (max-width: 768px) {
                .chat-container {
                    height: 90vh;
                    border-radius: 15px;
                }
                
                .message {
                    max-width: 85%;
                }
                
                .chat-header h1 {
                    font-size: 1.8rem;
                }
                
                .chat-input-container {
                    padding: 15px 20px;
                }
            }

            @media (max-width: 480px) {
                body {
                    padding: 10px;
                }
                
                .chat-container {
                    height: 95vh;
                    border-radius: 10px;
                }
                
                .message {
                    max-width: 90%;
                    padding: 14px 16px;
                }
                
                .chat-header {
                    padding: 20px 15px;
                }
                
                .chat-header h1 {
                    font-size: 1.5rem;
                }
            }
        </style>
    </head>
    <body>
        <div class="chat-container">
            <div class="chat-header">
                <h1>🤖 Assistant IA</h1>
                <p>Posez-moi n'importe quelle question et je vous aiderai</p>
            </div>
            
            <div class="error-message" id="errorMessage"></div>
            
            <div class="chat-messages" id="chatMessages">
                <div class="welcome-message">
                    Commencez une conversation avec votre assistant IA...
                </div>
            </div>
            
            <div class="typing-indicator" id="typingIndicator">
                L'assistant réfléchit<span class="typing-dots"><span>.</span><span>.</span><span>.</span></span>
            </div>
            
            <div class="chat-input-container">
                <input type="text" class="chat-input" id="chatInput" placeholder="Tapez votre message ici..." autocomplete="off">
                <button class="send-button" id="sendButton">
                    <svg width="24" height="24" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                        <path d="M2 21L23 12L2 3V10L17 12L2 14V21Z" fill="white"/>
                    </svg>
                </button>
            </div>
        </div>

        <script>
            document.addEventListener('DOMContentLoaded', function() {
                const chatMessages = document.getElementById('chatMessages');
                const chatInput = document.getElementById('chatInput');
                const sendButton = document.getElementById('sendButton');
                const typingIndicator = document.getElementById('typingIndicator');
                const errorMessage = document.getElementById('errorMessage');
                
                function getCurrentTime() {
                    const now = new Date();
                    return now.getHours().toString().padStart(2, '0') + ':' + 
                           now.getMinutes().toString().padStart(2, '0');
                }
                
                function addMessage(content, isUser) {
                    const welcomeMessage = chatMessages.querySelector('.welcome-message');
                    if (welcomeMessage) {
                        welcomeMessage.remove();
                    }
                    
                    const messageDiv = document.createElement('div');
                    messageDiv.className = `message ${isUser ? 'user-message' : 'bot-message'}`;
                    
                    const time = getCurrentTime();
                    messageDiv.innerHTML = `
                        <div class="message-content">${content}</div>
                        <div class="message-time">${time}</div>
                    `;
                    
                    chatMessages.appendChild(messageDiv);
                    chatMessages.scrollTop = chatMessages.scrollHeight;
                }
                
                function showError(message) {
                    errorMessage.textContent = message;
                    errorMessage.style.display = 'block';
                    setTimeout(() => {
                        errorMessage.style.display = 'none';
                    }, 5000);
                }
                
                async function sendMessage() {
                    const message = chatInput.value.trim();
                    if (!message) return;
                    
                    addMessage(message, true);
                    chatInput.value = '';
                    sendButton.disabled = true;
                    
                    typingIndicator.style.display = 'block';
                    chatMessages.scrollTop = chatMessages.scrollHeight;
                    
                    try {
                        const response = await fetch('/chat', {
                            method: 'POST',
                            headers: {
                                'Content-Type': 'application/json',
                            },
                            body: JSON.stringify({ message: message })
                        });
                        
                        const data = await response.json();
                        
                        typingIndicator.style.display = 'none';
                        
                        if (response.ok) {
                            addMessage(data.response, false);
                        } else {
                            showError(`Erreur: ${data.error || 'Une erreur est survenue'}`);
                        }
                    } catch (error) {
                        typingIndicator.style.display = 'none';
                        showError(`Erreur de connexion: Impossible de joindre le serveur`);
                        console.error('Erreur:', error);
                    } finally {
                        sendButton.disabled = false;
                        chatInput.focus();
                    }
                }
                
                sendButton.addEventListener('click', sendMessage);
                
                chatInput.addEventListener('keypress', function(e) {
                    if (e.key === 'Enter') {
                        sendMessage();
                    }
                });
                
                chatInput.focus();
                
                const chatContainer = document.querySelector('.chat-container');
                chatContainer.style.opacity = '0';
                chatContainer.style.transform = 'translateY(20px)';
                
                setTimeout(() => {
                    chatContainer.style.transition = 'opacity 0.5s ease, transform 0.5s ease';
                    chatContainer.style.opacity = '1';
                    chatContainer.style.transform = 'translateY(0)';
                }, 100);
            });
        </script>
    </body>
    </html>
    """

@app.route("/chat", methods=["POST"])
def chat():
    try:
        user_input = request.json.get("message")
        
        response = openai.chat.completions.create(
            model=deployment_name,
            messages=[{"role": "user", "content": user_input}],
            max_tokens=200
        )
        
        return jsonify({"response": response.choices[0].message.content})
    except Exception as e:
        return jsonify({"error": str(e)})

if __name__ == "__main__":
    app.run(debug=True)
