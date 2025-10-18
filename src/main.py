"""
Pushup Tracker - Main Application
A professional tool for tracking daily maximum pushup records
"""

import tkinter as tk
from tkinter import ttk, messagebox
import sys
import os
from datetime import datetime
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from database.db_handler import DatabaseHandler


class PushupTrackerApp:
    """Main application class for Pushup Tracker"""
    
    def __init__(self, root):
        """Initialize the application
        
        Args:
            root: tkinter root window
        """
        self.root = root
        self.root.title("Pushup Tracker - Max Daily Records")
        self.root.geometry("700x850")
        self.root.resizable(False, False)
        
        # Initialize database
        self.db = DatabaseHandler()
        
        # Color scheme (inspired by Advanced Port Killer)
        self.bg_color = "#f0f0f0"
        self.frame_bg = "#ffffff"
        self.accent_color = "#0078d4"
        self.success_color = "#28a745"
        self.text_color = "#000000"
        
        # Auto-refresh timer (initialize before building UI)
        self.auto_refresh_var = tk.BooleanVar(value=False)
        self.refresh_job = None
        
        # Chart reference
        self.chart_canvas = None
        self.chart_figure = None
        
        # Configure style
        self.setup_style()
        
        # Build UI
        self.build_ui()
        
        # Initial data load
        self.refresh_data()
    
    def setup_style(self):
        """Configure ttk styles"""
        style = ttk.Style()
        style.theme_use('clam')
        
        # Configure colors
        style.configure('TFrame', background=self.frame_bg)
        style.configure('TLabel', background=self.frame_bg, foreground=self.text_color)
        style.configure('TButton', padding=6)
        style.configure('Header.TLabel', font=('Segoe UI', 11, 'bold'), 
                       foreground=self.accent_color)
        style.configure('Success.TLabel', font=('Segoe UI', 10), 
                       foreground=self.success_color)
    
    def build_ui(self):
        """Build the main user interface"""
        # Configure root background
        self.root.configure(bg=self.bg_color)
        
        # Main container
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Title
        self.create_title(main_frame)
        
        # Add pushup section
        self.create_input_section(main_frame)
        
        # Status section
        self.create_status_section(main_frame)
        
        # Chart section
        self.create_chart_section(main_frame)
        
        # Quick actions
        self.create_quick_actions(main_frame)
    
    def create_title(self, parent):
        """Create title section"""
        title_frame = ttk.Frame(parent)
        title_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Icon and title
        title_label = tk.Label(
            title_frame,
            text="💪 Pushup Tracker - Max Records",
            font=("Segoe UI", 16, "bold"),
            fg=self.accent_color,
            bg=self.frame_bg
        )
        title_label.pack()
    
    def create_input_section(self, parent):
        """Create pushup input section"""
        input_frame = ttk.LabelFrame(parent, text="Record Today's Max", padding="10")
        input_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Input row
        input_row = ttk.Frame(input_frame)
        input_row.pack(fill=tk.X)
        
        # Count label
        count_label = ttk.Label(input_row, text="Max Pushups:")
        count_label.pack(side=tk.LEFT, padx=(0, 10))
        
        # Count entry
        self.count_entry = ttk.Entry(input_row, width=12, font=("Segoe UI", 10))
        self.count_entry.pack(side=tk.LEFT, padx=(0, 10))
        self.count_entry.bind('<Return>', lambda e: self.add_pushups())
        
        # Add/Update button
        add_btn = ttk.Button(
            input_row,
            text="⚡ Record",
            command=self.add_pushups,
            width=10
        )
        add_btn.pack(side=tk.LEFT, padx=(0, 5))
        
        # Manage Records button
        manage_btn = ttk.Button(
            input_row,
            text="📝 Manage",
            command=self.manage_records,
            width=10
        )
        manage_btn.pack(side=tk.LEFT, padx=(0, 5))
        
        # Settings button
        settings_btn = ttk.Button(
            input_row,
            text="⚙️ Settings",
            command=self.open_settings,
            width=10
        )
        settings_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        # Quick add buttons
        quick_frame = ttk.Frame(input_row)
        quick_frame.pack(side=tk.LEFT)
        
        for count in [25, 50, 75, 100]:
            btn = ttk.Button(
                quick_frame,
                text=f"{count}",
                width=5,
                command=lambda c=count: self.quick_add(c)
            )
            btn.pack(side=tk.LEFT, padx=2)
        
        # Info label
        info_label = ttk.Label(
            input_frame,
            text="💡 One record per day - updates automatically if you beat your max!",
            font=("Segoe UI", 9, "italic"),
            foreground="#666666"
        )
        info_label.pack(pady=(10, 0))
    
    def create_status_section(self, parent):
        """Create status display section"""
        status_frame = ttk.LabelFrame(parent, text="Status", padding="10")
        status_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Today's progress
        self.progress_label = tk.Label(
            status_frame,
            text="✓ Today's Max: 0 / 100 pushups (0%)",
            font=("Segoe UI", 11, "bold"),
            fg=self.success_color,
            bg=self.frame_bg,
            anchor=tk.W
        )
        self.progress_label.pack(fill=tk.X)
        
        # Progress bar
        self.progress_bar = ttk.Progressbar(
            status_frame,
            mode='determinate',
            length=300
        )
        self.progress_bar.pack(fill=tk.X, pady=(5, 10))
        
        # Statistics grid
        stats_frame = ttk.Frame(status_frame)
        stats_frame.pack(fill=tk.X)
        
        self.stat_labels = {}
        stats = [
            ('Days Tracked:', 'days'),
            ('Best Day:', 'best'),
            ('Average/Day:', 'average'),
            ('Days Hit Goal:', 'goal_days')
        ]
        
        for i, (label, key) in enumerate(stats):
            row = i // 2
            col = (i % 2) * 2
            
            lbl = ttk.Label(stats_frame, text=label, font=("Segoe UI", 9))
            lbl.grid(row=row, column=col, sticky=tk.W, padx=(0, 5), pady=2)
            
            val = ttk.Label(stats_frame, text="0", font=("Segoe UI", 9, "bold"))
            val.grid(row=row, column=col+1, sticky=tk.W, padx=(0, 20), pady=2)
            
            self.stat_labels[key] = val
    
    def create_chart_section(self, parent):
        """Create chart visualization section"""
        chart_frame = ttk.LabelFrame(parent, text="Progress Chart (Last 30 Days)", padding="10")
        chart_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        # Create matplotlib figure
        self.chart_figure = Figure(figsize=(6, 3), dpi=100, facecolor=self.frame_bg)
        self.chart_ax = self.chart_figure.add_subplot(111)
        
        # Create canvas
        self.chart_canvas = FigureCanvasTkAgg(self.chart_figure, chart_frame)
        self.chart_canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        
        # Initial empty chart
        self.update_chart()
    
    def create_records_section(self, parent):
        """Create records monitor section"""
        records_frame = ttk.LabelFrame(parent, text="Daily Records", padding="10")
        records_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        # Auto-refresh controls
        controls_frame = ttk.Frame(records_frame)
        controls_frame.pack(fill=tk.X, pady=(0, 5))
        
        auto_refresh_cb = ttk.Checkbutton(
            controls_frame,
            text="Auto-refresh (5s)",
            variable=self.auto_refresh_var,
            command=self.toggle_auto_refresh
        )
        auto_refresh_cb.pack(side=tk.LEFT)
        
        refresh_btn = ttk.Button(
            controls_frame,
            text="🔄 Refresh Now",
            command=self.refresh_data
        )
        refresh_btn.pack(side=tk.LEFT, padx=(10, 0))
        
        # Records table
        table_frame = ttk.Frame(records_frame)
        table_frame.pack(fill=tk.BOTH, expand=True)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(table_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Treeview
        columns = ('Date', 'Max Pushups', 'Updated At')
        self.records_tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show='headings',
            height=8,
            yscrollcommand=scrollbar.set
        )
        scrollbar.config(command=self.records_tree.yview)
        
        # Configure columns
        self.records_tree.heading('Date', text='Date')
        self.records_tree.heading('Max Pushups', text='Max Pushups')
        self.records_tree.heading('Updated At', text='Updated At')
        
        self.records_tree.column('Date', width=120)
        self.records_tree.column('Max Pushups', width=120, anchor=tk.CENTER)
        self.records_tree.column('Updated At', width=160)
        
        # Alternate row colors
        self.records_tree.tag_configure('oddrow', background='#f9f9f9')
        self.records_tree.tag_configure('evenrow', background='#ffffff')
        self.records_tree.tag_configure('goal', background='#d4edda')  # Green highlight for goal achievement
        
        self.records_tree.pack(fill=tk.BOTH, expand=True)
        
        # Context menu for deletion
        self.records_tree.bind('<Button-3>', self.show_context_menu)
    
    def create_quick_actions(self, parent):
        """Create quick actions section"""
        actions_frame = ttk.LabelFrame(parent, text="Quick Actions", padding="15")
        actions_frame.pack(fill=tk.X)
        
        # Button container - 2 rows
        row1_frame = ttk.Frame(actions_frame)
        row1_frame.pack(pady=(0, 10))
        
        row2_frame = ttk.Frame(actions_frame)
        row2_frame.pack()
        
        # Row 1 buttons
        manage_btn = ttk.Button(
            row1_frame,
            text="� Manage Records",
            command=self.manage_records,
            width=20
        )
        manage_btn.pack(side=tk.LEFT, padx=5)
        
        chart_btn = ttk.Button(
            row1_frame,
            text="📈 View Full Chart",
            command=self.show_full_chart,
            width=20
        )
        chart_btn.pack(side=tk.LEFT, padx=5)
        
        stats_btn = ttk.Button(
            row1_frame,
            text="📊 View Statistics",
            command=self.show_statistics,
            width=20
        )
        stats_btn.pack(side=tk.LEFT, padx=5)
        
        # Row 2 buttons
        settings_btn = ttk.Button(
            row2_frame,
            text="⚙️ Settings",
            command=self.open_settings,
            width=20
        )
        settings_btn.pack(side=tk.LEFT, padx=5)
        
        delete_btn = ttk.Button(
            row2_frame,
            text="�️ Delete Today",
            command=self.delete_today,
            width=20
        )
        delete_btn.pack(side=tk.LEFT, padx=5)
    
    def add_pushups(self):
        """Add or update pushup record"""
        try:
            count = int(self.count_entry.get())
            if count <= 0:
                messagebox.showwarning("Invalid Input", "Please enter a positive number")
                return
            
            success, message = self.db.add_record(count)
            
            if success:
                messagebox.showinfo("Success", message)
                self.count_entry.delete(0, tk.END)
                self.refresh_data()
            else:
                messagebox.showinfo("Info", message)
        except ValueError:
            messagebox.showwarning("Invalid Input", "Please enter a valid number")
    
    def quick_add(self, count):
        """Quick add predefined count"""
        success, message = self.db.add_record(count)
        
        if success:
            messagebox.showinfo("Success", message)
            self.refresh_data()
        else:
            messagebox.showinfo("Info", message)
    
    def refresh_data(self):
        """Refresh all displayed data"""
        # Get statistics
        stats = self.db.get_statistics()
        
        # Update progress
        today_max = stats['today_max']
        goal = stats['goal']
        progress = stats['today_progress']
        
        self.progress_label.config(
            text=f"✓ Today's Max: {today_max} / {goal} pushups ({progress}%)"
        )
        self.progress_bar['value'] = min(progress, 100)
        
        # Update statistics
        self.stat_labels['days'].config(text=f"{stats['days']:,}")
        self.stat_labels['best'].config(text=f"{stats['best']}")
        self.stat_labels['average'].config(text=f"{stats['average']}")
        self.stat_labels['goal_days'].config(text=f"{stats['goal_days']}")
        
        # Update chart
        self.update_chart()
        
        # Update records table
        self.refresh_records()
    
    def update_chart(self):
        """Update the progress chart"""
        # Get chart data
        dates, counts = self.db.get_chart_data(30)
        
        # Clear previous chart
        self.chart_ax.clear()
        
        if dates and counts:
            # Plot line chart
            self.chart_ax.plot(dates, counts, marker='o', linestyle='-', 
                             color=self.accent_color, linewidth=2, markersize=6)
            
            # Add goal line
            goal = self.db.get_goal()
            self.chart_ax.axhline(y=goal, color=self.success_color, 
                                 linestyle='--', linewidth=2, label=f'Goal: {goal}')
            
            # Styling
            self.chart_ax.set_xlabel('Date', fontsize=9)
            self.chart_ax.set_ylabel('Max Pushups', fontsize=9)
            self.chart_ax.grid(True, alpha=0.3)
            self.chart_ax.legend(loc='upper left', fontsize=8)
            
            # Rotate x-axis labels
            self.chart_figure.autofmt_xdate(rotation=45)
            
            # Format x-axis to show fewer labels
            if len(dates) > 10:
                step = len(dates) // 10
                self.chart_ax.set_xticks(range(0, len(dates), step))
                self.chart_ax.set_xticklabels([dates[i] for i in range(0, len(dates), step)], 
                                             fontsize=8)
            else:
                self.chart_ax.tick_params(axis='x', labelsize=8)
            
            self.chart_ax.tick_params(axis='y', labelsize=8)
        else:
            # No data yet
            self.chart_ax.text(0.5, 0.5, 'No data yet!\nStart tracking to see your progress.', 
                             ha='center', va='center', fontsize=11, color='gray')
            self.chart_ax.set_xlim(0, 1)
            self.chart_ax.set_ylim(0, 1)
            self.chart_ax.axis('off')
        
        self.chart_figure.tight_layout()
        self.chart_canvas.draw()
    
    def refresh_records(self):
        """Refresh records table - no longer used in main window"""
        # This method is kept for compatibility but does nothing
        # Records are now managed in the separate Manage Records window
        pass
    
    def toggle_auto_refresh(self):
        """Toggle auto-refresh"""
        if self.auto_refresh_var.get():
            self.start_auto_refresh()
        else:
            self.stop_auto_refresh()
    
    def start_auto_refresh(self):
        """Start auto-refresh timer"""
        self.refresh_data()
        self.refresh_job = self.root.after(5000, self.start_auto_refresh)
    
    def stop_auto_refresh(self):
        """Stop auto-refresh timer"""
        if self.refresh_job:
            self.root.after_cancel(self.refresh_job)
            self.refresh_job = None
    
    def show_context_menu(self, event):
        """Show context menu for record deletion"""
        item = self.records_tree.identify_row(event.y)
        if item:
            self.records_tree.selection_set(item)
            menu = tk.Menu(self.root, tearoff=0)
            menu.add_command(label="Delete Record", command=lambda: self.delete_record(item))
            menu.post(event.x_root, event.y_root)
    
    def delete_record(self, item_id):
        """Delete selected record"""
        if messagebox.askyesno("Confirm Delete", "Delete this record?"):
            if self.db.delete_record(int(item_id)):
                messagebox.showinfo("Success", "Record deleted")
                self.refresh_data()
            else:
                messagebox.showerror("Error", "Failed to delete record")
    
    def show_statistics(self):
        """Show detailed statistics"""
        stats = self.db.get_statistics()
        
        msg = f"""Overall Statistics:
        
Days Tracked: {stats['days']:,}
Best Single Day: {stats['best']}
Average per Day: {stats['average']}
Days Hit Goal ({stats['goal']}): {stats['goal_days']}

Today's Progress:
{stats['today_max']} / {stats['goal']} ({stats['today_progress']}%)

{'🎉 Goal achieved today!' if stats['today_max'] >= stats['goal'] else '💪 Keep pushing!'}"""
        
        messagebox.showinfo("Statistics", msg)
    
    def show_full_chart(self):
        """Show full-size chart in new window"""
        # Create new window
        chart_window = tk.Toplevel(self.root)
        chart_window.title("Progress Chart")
        chart_window.geometry("900x600")
        
        # Create larger figure
        fig = Figure(figsize=(10, 6), dpi=100)
        ax = fig.add_subplot(111)
        
        # Get data
        dates, counts = self.db.get_chart_data(90)  # Show more days
        
        if dates and counts:
            # Plot
            ax.plot(dates, counts, marker='o', linestyle='-', 
                   color=self.accent_color, linewidth=2, markersize=8)
            
            # Goal line
            goal = self.db.get_goal()
            ax.axhline(y=goal, color=self.success_color, 
                      linestyle='--', linewidth=2, label=f'Goal: {goal}')
            
            # Styling
            ax.set_title('Pushup Progress - Last 90 Days', fontsize=14, fontweight='bold')
            ax.set_xlabel('Date', fontsize=12)
            ax.set_ylabel('Max Pushups', fontsize=12)
            ax.grid(True, alpha=0.3)
            ax.legend(loc='upper left', fontsize=10)
            
            # Format x-axis
            if len(dates) > 15:
                step = len(dates) // 15
                ax.set_xticks(range(0, len(dates), step))
                ax.set_xticklabels([dates[i] for i in range(0, len(dates), step)])
            
            fig.autofmt_xdate(rotation=45)
        else:
            ax.text(0.5, 0.5, 'No data available', 
                   ha='center', va='center', fontsize=14)
        
        fig.tight_layout()
        
        # Add to window
        canvas = FigureCanvasTkAgg(fig, chart_window)
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        canvas.draw()
    
    def set_goal_dialog(self):
        """Show dialog to set goal"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Set Goal")
        dialog.geometry("300x120")
        dialog.resizable(False, False)
        dialog.transient(self.root)
        dialog.grab_set()
        
        # Center dialog
        dialog.update_idletasks()
        x = self.root.winfo_x() + (self.root.winfo_width() - dialog.winfo_width()) // 2
        y = self.root.winfo_y() + (self.root.winfo_height() - dialog.winfo_height()) // 2
        dialog.geometry(f"+{x}+{y}")
        
        frame = ttk.Frame(dialog, padding="20")
        frame.pack(fill=tk.BOTH, expand=True)
        
        label = ttk.Label(frame, text="Daily Pushup Goal:")
        label.pack(pady=(0, 10))
        
        current_goal = self.db.get_goal()
        goal_entry = ttk.Entry(frame, width=20)
        goal_entry.insert(0, str(current_goal))
        goal_entry.pack(pady=(0, 10))
        goal_entry.focus()
        
        def save_goal():
            try:
                new_goal = int(goal_entry.get())
                if new_goal <= 0:
                    messagebox.showwarning("Invalid Goal", "Goal must be positive")
                    return
                
                if self.db.set_goal(new_goal):
                    messagebox.showinfo("Success", f"Goal set to {new_goal}")
                    dialog.destroy()
                    self.refresh_data()
                else:
                    messagebox.showerror("Error", "Failed to set goal")
            except ValueError:
                messagebox.showwarning("Invalid Input", "Please enter a valid number")
        
        goal_entry.bind('<Return>', lambda e: save_goal())
        
        btn_frame = ttk.Frame(frame)
        btn_frame.pack()
        
        save_btn = ttk.Button(btn_frame, text="Save", command=save_goal)
        save_btn.pack(side=tk.LEFT, padx=5)
        
        cancel_btn = ttk.Button(btn_frame, text="Cancel", command=dialog.destroy)
        cancel_btn.pack(side=tk.LEFT, padx=5)
    
    def delete_today(self):
        """Delete today's record"""
        today_record = self.db.get_today_records()
        
        if not today_record:
            messagebox.showinfo("Info", "No record for today")
            return
        
        if messagebox.askyesno("Confirm Delete", "Delete today's record?"):
            if self.db.delete_record(today_record['id']):
                messagebox.showinfo("Success", "Today's record deleted")
                self.refresh_data()
            else:
                messagebox.showerror("Error", "Failed to delete record")
    
    def open_settings(self):
        """Open settings window"""
        # Create settings window
        settings_window = tk.Toplevel(self.root)
        settings_window.title("Settings")
        settings_window.geometry("450x400")
        settings_window.resizable(False, False)
        settings_window.transient(self.root)
        settings_window.grab_set()
        
        # Center window
        settings_window.update_idletasks()
        x = self.root.winfo_x() + (self.root.winfo_width() - settings_window.winfo_width()) // 2
        y = self.root.winfo_y() + (self.root.winfo_height() - settings_window.winfo_height()) // 2
        settings_window.geometry(f"+{x}+{y}")
        
        frame = ttk.Frame(settings_window, padding="20")
        frame.pack(fill=tk.BOTH, expand=True)
        
        # Title
        title_label = ttk.Label(
            frame,
            text="⚙️ Settings",
            font=("Segoe UI", 14, "bold"),
            foreground=self.accent_color
        )
        title_label.pack(pady=(0, 20))
        
        # Goal setting
        goal_frame = ttk.LabelFrame(frame, text="Daily Goal", padding="15")
        goal_frame.pack(fill=tk.X, pady=(0, 15))
        
        goal_input_frame = ttk.Frame(goal_frame)
        goal_input_frame.pack()
        
        goal_label = ttk.Label(goal_input_frame, text="Max Pushups Goal:")
        goal_label.pack(side=tk.LEFT, padx=(0, 10))
        
        current_goal = self.db.get_goal()
        goal_entry = ttk.Entry(goal_input_frame, width=15)
        goal_entry.insert(0, str(current_goal))
        goal_entry.pack(side=tk.LEFT)
        
        def save_settings():
            try:
                new_goal = int(goal_entry.get())
                if new_goal <= 0:
                    messagebox.showwarning("Invalid Goal", "Goal must be positive", parent=settings_window)
                    return
                
                if self.db.set_goal(new_goal):
                    messagebox.showinfo("Success", f"Goal set to {new_goal}", parent=settings_window)
                    self.refresh_data()
                else:
                    messagebox.showerror("Error", "Failed to set goal", parent=settings_window)
            except ValueError:
                messagebox.showwarning("Invalid Input", "Please enter a valid number", parent=settings_window)
        
        def reset_today():
            if messagebox.askyesno("Confirm", "Delete today's record?", parent=settings_window):
                today_record = self.db.get_today_records()
                if today_record:
                    if self.db.delete_record(today_record['id']):
                        messagebox.showinfo("Success", "Today's record deleted", parent=settings_window)
                        self.refresh_data()
                    else:
                        messagebox.showerror("Error", "Failed to delete record", parent=settings_window)
                else:
                    messagebox.showinfo("Info", "No record for today", parent=settings_window)
        
        def reset_database():
            if messagebox.askyesno("⚠️ WARNING", "This will DELETE ALL records!\nThis cannot be undone.\n\nAre you sure?", parent=settings_window):
                # Double confirmation
                if messagebox.askyesno("⚠️ FINAL CONFIRMATION", "Really delete everything?\nLast chance to cancel!", parent=settings_window):
                    try:
                        import os
                        db_path = self.db.db_path
                        self.db.get_connection().close()
                        os.remove(db_path)
                        # Reinitialize
                        self.db = DatabaseHandler()
                        messagebox.showinfo("Success", "Database reset complete", parent=settings_window)
                        self.refresh_data()
                    except Exception as e:
                        messagebox.showerror("Error", f"Failed to reset database: {e}", parent=settings_window)
        
        # Data Management section
        data_frame = ttk.LabelFrame(frame, text="Data Management", padding="15")
        data_frame.pack(fill=tk.X, pady=(0, 15))
        
        reset_today_btn = ttk.Button(data_frame, text="🗑️ Reset Today's Record", command=reset_today, width=30)
        reset_today_btn.pack(pady=(0, 10))
        
        reset_db_btn = ttk.Button(data_frame, text="⚠️ Reset All Data (Danger!)", command=reset_database, width=30)
        reset_db_btn.pack()
        
        # Buttons
        btn_frame = ttk.Frame(frame)
        btn_frame.pack()
        
        save_btn = ttk.Button(btn_frame, text="Save Goal", command=save_settings, width=15)
        save_btn.pack(side=tk.LEFT, padx=5)
        
        close_btn = ttk.Button(btn_frame, text="Close", command=settings_window.destroy, width=15)
        close_btn.pack(side=tk.LEFT, padx=5)
    
    def manage_records(self):
        """Open record management window"""
        # Create management window
        manage_window = tk.Toplevel(self.root)
        manage_window.title("Manage Records")
        manage_window.geometry("700x500")
        manage_window.resizable(False, False)
        
        # Main frame
        main_frame = ttk.Frame(manage_window, padding="15")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Title
        title_label = ttk.Label(
            main_frame,
            text="Manage Past Records",
            font=("Segoe UI", 14, "bold"),
            foreground=self.accent_color
        )
        title_label.pack(pady=(0, 15))
        
        # Instructions
        info_label = ttk.Label(
            main_frame,
            text="Double-click a record to edit, or right-click to delete",
            font=("Segoe UI", 9, "italic"),
            foreground="#666666"
        )
        info_label.pack(pady=(0, 10))
        
        # Table frame
        table_frame = ttk.Frame(main_frame)
        table_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 15))
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(table_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Treeview
        columns = ('Date', 'Max Pushups', 'Updated At')
        records_tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show='headings',
            height=15,
            yscrollcommand=scrollbar.set
        )
        scrollbar.config(command=records_tree.yview)
        
        # Configure columns
        records_tree.heading('Date', text='Date')
        records_tree.heading('Max Pushups', text='Max Pushups')
        records_tree.heading('Updated At', text='Updated At')
        
        records_tree.column('Date', width=150, anchor=tk.CENTER)
        records_tree.column('Max Pushups', width=150, anchor=tk.CENTER)
        records_tree.column('Updated At', width=200, anchor=tk.CENTER)
        
        # Alternate row colors
        records_tree.tag_configure('oddrow', background='#f9f9f9')
        records_tree.tag_configure('evenrow', background='#ffffff')
        records_tree.tag_configure('goal', background='#d4edda')
        
        records_tree.pack(fill=tk.BOTH, expand=True)
        
        # Load records function
        def load_records():
            # Clear existing
            for item in records_tree.get_children():
                records_tree.delete(item)
            
            # Load all records
            records = self.db.get_recent_records(365)  # Last year
            goal = self.db.get_goal()
            
            for i, record in enumerate(records):
                # Determine tag
                if record['max_count'] >= goal:
                    tag = 'goal'
                else:
                    tag = 'evenrow' if i % 2 == 0 else 'oddrow'
                
                # Format timestamp
                updated_at = record.get('updated_at', '')
                if updated_at:
                    try:
                        dt = datetime.strptime(updated_at, '%Y-%m-%d %H:%M:%S')
                        updated_display = dt.strftime('%Y-%m-%d %H:%M')
                    except:
                        updated_display = updated_at
                else:
                    updated_display = ''
                
                records_tree.insert(
                    '',
                    tk.END,
                    values=(
                        record['date'],
                        record['max_count'],
                        updated_display
                    ),
                    tags=(tag,),
                    iid=str(record['id'])
                )
        
        # Edit record function
        def edit_record(event=None):
            selection = records_tree.selection()
            if not selection:
                return
            
            item_id = selection[0]
            values = records_tree.item(item_id, 'values')
            date = values[0]
            current_count = int(values[1])
            
            # Create edit dialog
            edit_dialog = tk.Toplevel(manage_window)
            edit_dialog.title("Edit Record")
            edit_dialog.geometry("350x180")
            edit_dialog.resizable(False, False)
            edit_dialog.transient(manage_window)
            edit_dialog.grab_set()
            
            # Center dialog
            edit_dialog.update_idletasks()
            x = manage_window.winfo_x() + (manage_window.winfo_width() - edit_dialog.winfo_width()) // 2
            y = manage_window.winfo_y() + (manage_window.winfo_height() - edit_dialog.winfo_height()) // 2
            edit_dialog.geometry(f"+{x}+{y}")
            
            frame = ttk.Frame(edit_dialog, padding="20")
            frame.pack(fill=tk.BOTH, expand=True)
            
            # Date label
            date_lbl = ttk.Label(frame, text=f"Editing record for: {date}", font=("Segoe UI", 10, "bold"))
            date_lbl.pack(pady=(0, 15))
            
            # Max count input
            count_frame = ttk.Frame(frame)
            count_frame.pack(pady=(0, 15))
            
            count_label = ttk.Label(count_frame, text="Max Pushups:")
            count_label.pack(side=tk.LEFT, padx=(0, 10))
            
            count_entry = ttk.Entry(count_frame, width=15)
            count_entry.insert(0, str(current_count))
            count_entry.pack(side=tk.LEFT)
            count_entry.focus()
            count_entry.select_range(0, tk.END)
            
            def save_edit():
                try:
                    new_count = int(count_entry.get())
                    if new_count <= 0:
                        messagebox.showwarning("Invalid Input", "Count must be positive", parent=edit_dialog)
                        return
                    
                    success, message = self.db.update_record_by_date(date, new_count)
                    
                    if success:
                        messagebox.showinfo("Success", message, parent=edit_dialog)
                        edit_dialog.destroy()
                        load_records()
                        self.refresh_data()  # Refresh main window
                    else:
                        messagebox.showerror("Error", message, parent=edit_dialog)
                except ValueError:
                    messagebox.showwarning("Invalid Input", "Please enter a valid number", parent=edit_dialog)
            
            count_entry.bind('<Return>', lambda e: save_edit())
            
            # Buttons
            btn_frame = ttk.Frame(frame)
            btn_frame.pack()
            
            save_btn = ttk.Button(btn_frame, text="Save", command=save_edit, width=12)
            save_btn.pack(side=tk.LEFT, padx=5)
            
            cancel_btn = ttk.Button(btn_frame, text="Cancel", command=edit_dialog.destroy, width=12)
            cancel_btn.pack(side=tk.LEFT, padx=5)
        
        # Delete record function
        def delete_record(event=None):
            selection = records_tree.selection()
            if not selection:
                return
            
            item_id = selection[0]
            values = records_tree.item(item_id, 'values')
            date = values[0]
            
            if messagebox.askyesno("Confirm Delete", f"Delete record for {date}?", parent=manage_window):
                if self.db.delete_record(int(item_id)):
                    messagebox.showinfo("Success", "Record deleted", parent=manage_window)
                    load_records()
                    self.refresh_data()  # Refresh main window
                else:
                    messagebox.showerror("Error", "Failed to delete record", parent=manage_window)
        
        # Context menu
        def show_context_menu(event):
            item = records_tree.identify_row(event.y)
            if item:
                records_tree.selection_set(item)
                menu = tk.Menu(manage_window, tearoff=0)
                menu.add_command(label="Edit Record", command=edit_record)
                menu.add_command(label="Delete Record", command=delete_record)
                menu.post(event.x_root, event.y_root)
        
        # Bind events
        records_tree.bind('<Double-1>', edit_record)
        records_tree.bind('<Button-3>', show_context_menu)
        
        # Button frame
        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(fill=tk.X)
        
        # Buttons
        refresh_btn = ttk.Button(btn_frame, text="🔄 Refresh", command=load_records)
        refresh_btn.pack(side=tk.LEFT, padx=5)
        
        close_btn = ttk.Button(btn_frame, text="Close", command=manage_window.destroy)
        close_btn.pack(side=tk.RIGHT, padx=5)
        
        # Initial load
        load_records()


def main():
    """Main entry point"""
    root = tk.Tk()
    app = PushupTrackerApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
