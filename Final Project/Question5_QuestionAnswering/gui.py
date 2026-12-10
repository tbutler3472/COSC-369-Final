import tkinter as tk
from tkinter import ttk
from tkinter.scrolledtext import ScrolledText
import threading
import queue

from agent import ScheduleAgent


class ChatApplication:

    # Initialize the application
    def __init__(self, root):
        self.root = root
        self.agent = ScheduleAgent()
        self.results = queue.Queue()

        root.title("University Schedule AI Assistant")
        root.geometry("850x550")
        root.minsize(650, 450)
        root.configure(bg="#f1f5f9")

        # Configure the window layout
        root.grid_columnconfigure(0, weight=1)
        root.grid_rowconfigure(1, weight=1)

        # Application header
        header = tk.Frame(root, bg="#172554")
        header.grid(row=0, column=0, sticky="ew")

        tk.Label(
            header,
            text="University Schedule AI Assistant",
            font=("Segoe UI", 20, "bold"),
            bg="#172554",
            fg="white"
        ).pack(pady=(12, 4))

        tk.Label(
            header,
            text="Syllabus and Faculty Question Answering System",
            font=("Segoe UI", 10),
            bg="#172554",
            fg="#cbd5e1"
        ).pack(pady=(0, 12))

        # Conversation display
        self.chat = ScrolledText(
            root,
            height=12,
            wrap=tk.WORD,
            font=("Segoe UI", 11),
            bg="white",
            fg="#1e293b",
            padx=15,
            pady=15,
            relief="flat",
            spacing1=3,
            spacing3=5
        )

        self.chat.grid(
            row=1,
            column=0,
            sticky="nsew",
            padx=15,
            pady=12
        )

        self.chat.tag_config(
            "user",
            foreground="#1d4ed8",
            font=("Segoe UI", 11, "bold")
        )

        self.chat.tag_config(
            "assistant",
            foreground="#166534",
            font=("Segoe UI", 11, "bold")
        )

        self.chat.configure(state="disabled")

        # Question input
        input_frame = tk.Frame(root, bg="#f1f5f9")

        input_frame.grid(
            row=2,
            column=0,
            sticky="ew",
            padx=15
        )

        self.entry = ttk.Entry(
            input_frame,
            font=("Segoe UI", 12)
        )

        self.entry.pack(
            side="left",
            fill="x",
            expand=True,
            ipady=8
        )

        self.entry.bind("<Return>", self.send_message)

        # Send button
        self.send_button = ttk.Button(
            input_frame,
            text="Send",
            command=self.send_message
        )

        self.send_button.pack(
            side="left",
            padx=(10, 0),
            ipady=6
        )

        # Clear conversation button
        self.clear_button = ttk.Button(
            input_frame,
            text="Clear Chat",
            command=self.clear_chat
        )

        self.clear_button.pack(
            side="left",
            padx=(10, 0),
            ipady=6
        )

        # Application status
        self.status = tk.StringVar(
            value="Ready - Enter your question above"
        )

        tk.Label(
            root,
            textvariable=self.status,
            bg="#f1f5f9",
            fg="#475569",
            font=("Segoe UI", 10),
            wraplength=600
        ).grid(
            row=3,
            column=0,
            sticky="ew",
            pady=(8, 3)
        )

        # Execution trace
        self.trace = tk.StringVar(
            value="Local AI Model: Llama 3.2 | RAG Enabled"
        )

        tk.Label(
            root,
            textvariable=self.trace,
            bg="#f1f5f9",
            fg="#64748b",
            font=("Segoe UI", 9),
            wraplength=600
        ).grid(
            row=4,
            column=0,
            sticky="ew",
            pady=(0, 10)
        )

        self.welcome_message()

        self.entry.focus_set()

        self.root.after(100, self.check_results)

    # Display the welcome message
    def welcome_message(self):
        self.add_message(
            "AI Assistant",
            "Hello! I am your university schedule AI assistant.\n\n"
            "You can ask me questions about professors, "
            "class schedules, office hours, course locations, "
            "grading, assignments and syllabus policies.\n\n"
            "You can also ask follow-up questions.",
            "assistant"
        )

    # Display conversation messages
    def add_message(self, sender, message, tag):
        self.chat.configure(state="normal")

        self.chat.insert(
            tk.END,
            sender + ":\n",
            tag
        )

        self.chat.insert(
            tk.END,
            message + "\n\n"
        )

        self.chat.configure(state="disabled")
        self.chat.see(tk.END)

    # Submit a question
    def send_message(self, event=None):
        question = self.entry.get().strip()

        if not question:
            return

        if str(self.send_button["state"]) == "disabled":
            return

        self.add_message(
            "You",
            question,
            "user"
        )

        self.entry.delete(0, tk.END)

        self.send_button.configure(state="disabled")
        self.clear_button.configure(state="disabled")
        self.entry.configure(state="disabled")

        self.status.set(
            "AI is retrieving information and generating an answer..."
        )

        self.trace.set(
            "Processing question using retrieval and reasoning..."
        )

        # Process questions without freezing the interface
        threading.Thread(
            target=self.process_question,
            args=(question,),
            daemon=True
        ).start()

    # Generate an answer
    def process_question(self, question):
        try:
            answer = self.agent.ask(question)
            trace = self.agent.last_trace.copy()

        except Exception as error:
            answer = f"Error: {error}"
            trace = {}

        self.results.put((answer, trace))

    # Display completed answers
    def check_results(self):
        try:
            answer, trace = self.results.get_nowait()

            self.add_message(
                "AI Assistant",
                answer,
                "assistant"
            )

            self.status.set(
                "Ready - Enter your next question"
            )

            intent = trace.get(
                "intent", "Unknown"
            ).replace("_", " ").title()

            records = trace.get(
                "retrieved_records", 0
            )

            policies = trace.get(
                "retrieved_policies", 0
            )

            reasoning = trace.get(
                "reasoning", []
            )

            corrected = trace.get(
                "answer_corrected", False
            )

            reasoning_text = (
                "Applied" if reasoning else "Not required"
            )

            validation_text = (
                "Corrected" if corrected else "No correction"
            )

            self.trace.set(
                f"Intent: {intent} | "
                f"Retrieved Records: {records} | "
                f"Policies: {policies} | "
                f"Reasoning: {reasoning_text} | "
                f"Validation: {validation_text}"
            )

            self.send_button.configure(state="normal")
            self.clear_button.configure(state="normal")
            self.entry.configure(state="normal")

            self.entry.focus_set()

        except queue.Empty:
            pass

        self.root.after(100, self.check_results)

    # Reset the conversation
    def clear_chat(self):
        self.agent.clear_history()

        self.chat.configure(state="normal")
        self.chat.delete("1.0", tk.END)
        self.chat.configure(state="disabled")

        self.entry.delete(0, tk.END)

        self.status.set(
            "Ready - Enter your question above"
        )

        self.trace.set(
            "Local AI Model: Llama 3.2 | RAG Enabled"
        )

        self.welcome_message()

        self.entry.focus_set()


# Start the application
if __name__ == "__main__":
    root = tk.Tk()
    app = ChatApplication(root)
    root.mainloop()
