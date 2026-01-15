import tkinter as tk
from tkinter import ttk, messagebox
import nltk
from nltk.sentiment import SentimentIntensityAnalyzer
import random

nltk.download('vader_lexicon')

class SentimentApp:
    def __init__(self, master):
        self.master = master
        master.title("Sentiment Analysis with Sarcasm Detector")
        master.geometry("800x600")
        master.configure(bg="#f0f0f0")
        
        # Configure styles
        SentimentApp= ttk.Style()
        SentimentApp.configure('TFrame', background='#f0f0f0')
        SentimentApp.configure('TLabel', background='#f0f0f0', font=('Helvetica', 10))
        SentimentApp.configure('TButton', font=('Helvetica', 10), padding=5)
        SentimentApp.configure('TEntry', font=('Helvetica', 10), padding=5)
        
        # Create main containers
        self.top_frame = ttk.Frame(master)
        self.top_frame.pack(pady=10, fill=tk.X)
        
        self.middle_frame = ttk.Frame(master)
        self.middle_frame.pack(pady=10, fill=tk.BOTH, expand=True)
        
        self.bottom_frame = ttk.Frame(master)
        self.bottom_frame.pack(pady=10, fill=tk.X)
        
        #top frame
        self.label = ttk.Label(self.top_frame, text="Enter text for sentiment analysis:", font=('Helvetica', 12, 'bold'))
        self.label.pack(anchor=tk.W)
        
        #Text input with scrollbar
        self.text_scroll = tk.Scrollbar(self.middle_frame)
        self.text_input = tk.Text(self.middle_frame, height=10, wrap=tk.WORD, yscrollcommand=self.text_scroll.set,
                                font=('Helvetica', 10), padx=5, pady=5, bg='white', fg='black')
        self.text_scroll.config(command=self.text_input.yview)
        
        self.text_input.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.text_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Widgets in bottom frame
        self.analyze_button = ttk.Button(self.bottom_frame, text="Analyze Sentiment", command=self.analyze_sentiment)
        self.analyze_button.pack(side=tk.LEFT, padx=5)
        
        self.chatbot_button = ttk.Button(self.bottom_frame, text="Check for Sarcasm", command=self.check_sarcasm)
        self.chatbot_button.pack(side=tk.LEFT, padx=5)
        
        self.clear_button = ttk.Button(self.bottom_frame, text="Clear", command=self.clear_text)
        self.clear_button.pack(side=tk.LEFT, padx=5)
        
        # Results display
        self.result_frame = ttk.Frame(master)
        self.result_frame.pack(pady=10, fill=tk.X)
        
        self.result_label = ttk.Label(self.result_frame, text="Analysis Results:", font=('Helvetica', 12, 'bold'))
        self.result_label.pack(anchor=tk.W)
        
        self.result_text = tk.Text(self.result_frame, height=6, wrap=tk.WORD, state=tk.DISABLED,
                                 font=('Helvetica', 10), padx=5, pady=5, bg='white', fg='black')
        self.result_text.pack(fill=tk.BOTH, expand=True)
        
        # Initialize sentiment analyzer
        self.sia = SentimentIntensityAnalyzer()
        
        # Sarcasm detection phrases
        self.sarcasm_responses = [
            "Hmm, this might be sarcastic. The words seem positive but the tone feels off.",
            "I detect possible sarcasm here. The sentiment score doesn't match the likely intent.",
            "This could be sarcastic. The sentiment analysis shows {score}, but the context suggests otherwise.",
            "Warning: Possible sarcasm detected. The positive/negative words seem to be used ironically.",
            "Our analysis indicates this might be sarcastic. The sentiment polarity is {score} but the phrasing suggests opposite meaning."
        ]
        
        self.non_sarcasm_responses = [
            "This doesn't appear to be sarcastic. The sentiment seems genuine.",
            "No obvious sarcasm detected. The sentiment aligns with the content.",
            "Our analysis suggests this is not sarcastic. The words match the sentiment.",
            "This seems like a genuine statement. Sentiment score {score} aligns with content.",
            "No sarcasm flags detected. The emotional tone matches the literal meaning."
        ]
    
    def analyze_sentiment(self):
        text = self.text_input.get("1.0", tk.END).strip()
        if not text:
            messagebox.showwarning("Input Error", "Please enter some text to analyze.")
            return
        
        self.result_text.config(state=tk.NORMAL)
        self.result_text.delete("1.0", tk.END)
        
        # Get sentiment scores
        scores = self.sia.polarity_scores(text)
        
        # Display results
        self.result_text.insert(tk.END, f"Text: {text[:200]}...\n\n" if len(text) > 200 else f"Text: {text}\n\n")
        self.result_text.insert(tk.END, f"Positive: {scores['pos']:.2f}\n")
        self.result_text.insert(tk.END, f"Negative: {scores['neg']:.2f}\n")
        self.result_text.insert(tk.END, f"Neutral: {scores['neu']:.2f}\n")
        self.result_text.insert(tk.END, f"Compound: {scores['compound']:.2f}\n\n")
        
        # Determine overall sentiment
        if scores['compound'] >= 0.05:
            sentiment = "Positive"
            color = "green"
        elif scores['compound'] <= -0.05:
            sentiment = "Negative"
            color = "red"
        else:
            sentiment = "Neutral"
            color = "blue"
        
        self.result_text.insert(tk.END, f"Overall Sentiment: ")
        self.result_text.insert(tk.END, sentiment, f"sentiment_tag")
        self.result_text.tag_config("sentiment_tag", foreground=color, font=('Helvetica', 10, 'bold'))
        
        self.result_text.config(state=tk.DISABLED)
    
    def check_sarcasm(self):
        text = self.text_input.get("1.0", tk.END).strip()
        if not text:
            messagebox.showwarning("Input Error", "Please enter some text to analyze.")
            return
        
        scores = self.sia.polarity_scores(text)
        
        # Simple sarcasm detection heuristic
        is_sarcastic = False
        
        # Rule 1: Positive words but negative context
        if scores['pos'] > 0.3 and scores['compound'] < -0.1:
            is_sarcastic = True
        
        # Rule 2: Extreme positive/negative with opposite compound
        if (scores['pos'] > 0.6 and scores['compound'] < 0) or (scores['neg'] > 0.6 and scores['compound'] > 0):
            is_sarcastic = True
        
        # Rule 3: Question marks or exclamations with neutral sentiment
        if ('?' in text or '!' in text) and abs(scores['compound']) < 0.2:
            is_sarcastic = True
        
        # Generate response
        if is_sarcastic:
            response = random.choice(self.sarcasm_responses)
            response = response.replace("{score}", f"{scores['compound']:.2f}")
        else:
            response = random.choice(self.non_sarcasm_responses)
            response = response.replace("{score}", f"{scores['compound']:.2f}")
        
        # Show chatbot response
        self.show_chatbot_response(response)
    
    def show_chatbot_response(self, response):
        chatbot_window = tk.Toplevel(self.master)
        chatbot_window.title("Sarcasm Detector Chatbot")
        chatbot_window.geometry("500x300")
        chatbot_window.configure(bg="#f0f0f0")
        
        # Chatbot image placeholder (would be an actual image in production)
        image_label = ttk.Label(chatbot_window, text="🤖", font=('Helvetica', 48))
        image_label.pack(pady=10)
        
        # Chatbot response
        response_text = tk.Text(chatbot_window, wrap=tk.WORD, height=8, width=50,
                              font=('Helvetica', 10), padx=10, pady=10)
        response_text.insert(tk.END, response)
        response_text.config(state=tk.DISABLED)
        response_text.pack(fill=tk.BOTH, expand=True, padx=10)
        
        # Close button
        close_button = ttk.Button(chatbot_window, text="Close", command=chatbot_window.destroy)
        close_button.pack(pady=10)
    
    def clear_text(self):
        self.text_input.delete("1.0", tk.END)
        self.result_text.config(state=tk.NORMAL)
        self.result_text.delete("1.0", tk.END)
        self.result_text.config(state=tk.DISABLED)

if __name__ == "__main__":
    root = tk.Tk()
    app = SentimentApp(root)
    root.mainloop()
