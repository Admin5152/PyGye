import tkinter as tk
from tkinter import ttk
import threading
import time
import os
import platform

class PopupManager:
    def __init__(self):
        """Initialize the popup manager"""
        self.active_popups = []
        self.popup_queue = []
        self.popup_thread = None
        self.running = True
        
        # Popup configuration
        self.popup_config = {
            'pointing': {
                'title': '🎯 ONE DETECTED!',
                'message': 'Index finger pointing gesture detected!',
                'color': '#e74c3c',
                'icon': '☝️',
                'sound': 'notification.wav'
            },
            'open_palm': {
                'title': '✋ OPEN PALM!',
                'message': 'Open palm gesture detected!',
                'color': '#3498db',
                'icon': '✋',
                'sound': 'notification.wav'
            },
            'closed_fist': {
                'title': '👊 FIST DETECTED!',
                'message': 'Closed fist gesture detected!',
                'color': '#9b59b6',
                'icon': '👊',
                'sound': 'notification.wav'
            },
            'peace_sign': {
                'title': '✌️ PEACE SIGN!',
                'message': 'Peace sign (V-sign) detected!',
                'color': '#2ecc71',
                'icon': '✌️',
                'sound': 'notification.wav'
            },
            'thumbs_up': {
                'title': '👍 THUMBS UP!',
                'message': 'Thumbs up gesture detected!',
                'color': '#f39c12',
                'icon': '👍',
                'sound': 'notification.wav'
            },
            'ok_sign': {
                'title': '👌 OK SIGN!',
                'message': 'OK sign (thumb and index circle) detected!',
                'color': '#1abc9c',
                'icon': '👌',
                'sound': 'notification.wav'
            }
        }
        
        # Start popup thread
        self.start_popup_thread()
    
    def start_popup_thread(self):
        """Start the popup management thread"""
        try:
            self.popup_thread = threading.Thread(target=self.popup_worker, daemon=True)
            self.popup_thread.start()
        except Exception as e:
            print(f"❌ Error starting popup thread: {e}")
    
    def show_gesture_popup(self, gesture_type):
        """Show a popup for a detected gesture"""
        try:
            if gesture_type in self.popup_config:
                config = self.popup_config[gesture_type]
                self.popup_queue.append(config)
            else:
                # Default popup for unknown gestures
                config = {
                    'title': '🎯 GESTURE DETECTED!',
                    'message': f'Gesture "{gesture_type}" detected!',
                    'color': '#95a5a6',
                    'icon': '🎯',
                    'sound': 'notification.wav'
                }
                self.popup_queue.append(config)
        except Exception as e:
            print(f"❌ Error showing gesture popup: {e}")
    
    def show_custom_popup(self, title, message, color='#3498db', icon='🎯'):
        """Show a custom popup with specified parameters"""
        try:
            config = {
                'title': title,
                'message': message,
                'color': color,
                'icon': icon,
                'sound': 'notification.wav'
            }
            self.popup_queue.append(config)
        except Exception as e:
            print(f"❌ Error showing custom popup: {e}")
    
    def popup_worker(self):
        """Worker thread for managing popups"""
        try:
            while self.running:
                if self.popup_queue:
                    config = self.popup_queue.pop(0)
                    self.create_popup(config)
                    time.sleep(0.5)  # Small delay between popups
                else:
                    time.sleep(0.1)
        except Exception as e:
            print(f"❌ Error in popup worker: {e}")
    
    def create_popup(self, config):
        """Create and display a popup window"""
        try:
            # Create popup window
            popup = tk.Toplevel()
            popup.title(config['title'])
            popup.geometry('400x300')
            popup.configure(bg=config['color'])
            
            # Make popup stay on top
            popup.attributes('-topmost', True)
            
            # Center the popup on screen
            popup.update_idletasks()
            x = (popup.winfo_screenwidth() // 2) - (popup.winfo_width() // 2)
            y = (popup.winfo_screenheight() // 2) - (popup.winfo_height() // 2)
            popup.geometry(f'+{x}+{y}')
            
            # Add to active popups list
            self.active_popups.append(popup)
            
            # Configure popup style
            style = ttk.Style()
            style.configure('Popup.TFrame', background=config['color'])
            style.configure('Popup.TLabel', background=config['color'], foreground='white')
            
            # Main container
            main_frame = ttk.Frame(popup, style='Popup.TFrame')
            main_frame.pack(fill='both', expand=True, padx=20, pady=20)
            
            # Icon and title
            title_frame = ttk.Frame(main_frame, style='Popup.TFrame')
            title_frame.pack(fill='x', pady=(0, 20))
            
            icon_label = ttk.Label(title_frame, text=config['icon'], 
                                  font=('Arial', 48), style='Popup.TLabel')
            icon_label.pack()
            
            title_label = ttk.Label(title_frame, text=config['title'], 
                                   font=('Arial', 24, 'bold'), style='Popup.TLabel')
            title_label.pack(pady=(10, 0))
            
            # Message
            message_label = ttk.Label(main_frame, text=config['message'], 
                                    font=('Arial', 14), style='Popup.TLabel',
                                    wraplength=350, justify='center')
            message_label.pack(pady=(0, 20))
            
            # Timestamp
            timestamp = time.strftime('%H:%M:%S')
            time_label = ttk.Label(main_frame, text=f'Detected at {timestamp}', 
                                  font=('Arial', 10), style='Popup.TLabel')
            time_label.pack()
            
            # Close button
            button_frame = ttk.Frame(main_frame, style='Popup.TFrame')
            button_frame.pack(fill='x', pady=(20, 0))
            
            close_btn = tk.Button(button_frame, text='Close', 
                                 font=('Arial', 12, 'bold'),
                                 bg='white', fg=config['color'],
                                 relief='flat', padx=20, pady=10,
                                 command=lambda: self.close_popup(popup))
            close_btn.pack()
            
            # Auto-close after 5 seconds
            popup.after(5000, lambda: self.close_popup(popup))
            
            # Play sound notification
            self.play_sound(config['sound'])
            
            # Add some animation
            self.animate_popup(popup)
            
        except Exception as e:
            print(f"❌ Error creating popup: {e}")
    
    def animate_popup(self, popup):
        """Add entrance animation to the popup"""
        try:
            # Start with 0 opacity and scale
            popup.attributes('-alpha', 0.0)
            popup.geometry('1x1')
            
            # Animate to full size and opacity
            def animate_step(step=0):
                try:
                    if step <= 10 and popup.winfo_exists():
                        alpha = step / 10.0
                        scale = 0.5 + (step / 10.0) * 0.5
                        
                        popup.attributes('-alpha', alpha)
                        
                        # Calculate scaled size
                        width = int(400 * scale)
                        height = int(300 * scale)
                        
                        # Center the scaled popup
                        x = (popup.winfo_screenwidth() // 2) - (width // 2)
                        y = (popup.winfo_screenheight() // 2) - (height // 2)
                        
                        popup.geometry(f'{width}x{height}+{x}+{y}')
                        
                        if step < 10:
                            popup.after(50, lambda: animate_step(step + 1))
                        else:
                            # Set final size and position
                            popup.geometry('400x300')
                            x = (popup.winfo_screenwidth() // 2) - (400 // 2)
                            y = (popup.winfo_screenheight() // 2) - (300 // 2)
                            popup.geometry(f'400x300+{x}+{y}')
                except Exception as e:
                    print(f"❌ Error in popup animation: {e}")
            
            animate_step()
            
        except Exception as e:
            print(f"❌ Error starting popup animation: {e}")
    
    def close_popup(self, popup):
        """Close a specific popup"""
        try:
            if popup in self.active_popups:
                self.active_popups.remove(popup)
            
            if popup.winfo_exists():
                popup.destroy()
        except Exception as e:
            print(f"❌ Error closing popup: {e}")
    
    def close_all_popups(self):
        """Close all active popups"""
        try:
            for popup in self.active_popups[:]:
                self.close_popup(popup)
        except Exception as e:
            print(f"❌ Error closing all popups: {e}")
    
    def play_sound(self, sound_file):
        """Play a sound notification"""
        try:
            # Try to play system sound
            if platform.system() == 'Darwin':  # macOS
                os.system(f'afplay /System/Library/Sounds/{sound_file}')
            elif platform.system() == 'Windows':
                try:
                    import winsound
                    winsound.MessageBeep()
                except ImportError:
                    # Fallback for Windows without winsound
                    print(f"🔊 Sound notification: {sound_file}")
            elif platform.system() == 'Linux':
                os.system(f'paplay /usr/share/sounds/freedesktop/stereo/{sound_file}')
            else:
                # Fallback: just print a message
                print(f"🔊 Sound notification: {sound_file}")
        except Exception as e:
            # If sound fails, just continue silently
            print(f"🔊 Sound notification failed: {e}")
    
    def update_popup_config(self, gesture_type, new_config):
        """Update the configuration for a specific gesture type"""
        try:
            if gesture_type in self.popup_config:
                self.popup_config[gesture_type].update(new_config)
                return True
            return False
        except Exception as e:
            print(f"❌ Error updating popup config: {e}")
            return False
    
    def get_popup_config(self, gesture_type):
        """Get the current configuration for a gesture type"""
        try:
            return self.popup_config.get(gesture_type, {})
        except Exception as e:
            print(f"❌ Error getting popup config: {e}")
            return {}
    
    def cleanup(self):
        """Clean up resources"""
        try:
            self.running = False
            self.close_all_popups()
            
            if self.popup_thread and self.popup_thread.is_alive():
                self.popup_thread.join(timeout=1.0)
        except Exception as e:
            print(f"❌ Error cleaning up popup manager: {e}")

# Example usage and testing
if __name__ == "__main__":
    try:
        # Test the popup manager
        root = tk.Tk()
        root.withdraw()  # Hide the main window
        
        popup_manager = PopupManager()
        
        # Test different popups
        def test_popup(gesture):
            popup_manager.show_gesture_popup(gesture)
        
        # Create test buttons
        test_frame = tk.Frame(root)
        test_frame.pack(padx=20, pady=20)
        
        gestures = ['pointing', 'open_palm', 'closed_fist', 'peace_sign', 'thumbs_up', 'ok_sign']
        
        for gesture in gestures:
            btn = tk.Button(test_frame, text=f'Test {gesture}', 
                           command=lambda g=gesture: test_popup(g))
            btn.pack(pady=5)
        
        root.mainloop()
        
    except Exception as e:
        print(f"❌ Error in popup manager test: {e}")
