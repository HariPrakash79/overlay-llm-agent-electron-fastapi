# File: python/app/gui_agent/local_env.py
# Project: Tip Desktop Assistant
# Description: Local macOS GUI automation environment built on pyautogui with screenshot and recording helpers.

# Copyright (C) 2025 Tencent. All rights reserved.
# License: Licensed under the License Terms of Youtu-Tip (see license at repository root).
# Warranty: Provided on an "AS IS" basis, without warranties or conditions of any kind.
# Modifications must retain this notice.

import logging
import time
import pyautogui
import threading
from typing import Dict, Any, Tuple, Optional
from io import BytesIO
from PIL import Image
import numpy as np

logger = logging.getLogger("desktopenv.local_macos")


class LocalMacOSEnv:
    """Local macOS environment for GUI automation tasks."""
    
    def __init__(
        self,
        action_space: str = "pyautogui",
        screen_width: int = None,
        screen_height: int = None,
        platform: str = "macos",
        downsample_factor: int = 2,  # NOTE: translated comment
    ):
        """Translated docstring."""
        self.action_space = action_space
        self.platform = platform
        self.downsample_factor = downsample_factor
        
# NOTE: translated comment
        if screen_width is None or screen_height is None:
            screen_size = pyautogui.size()
            self.screen_width = screen_size.width
            self.screen_height = screen_size.height
        else:
            self.screen_width = screen_width
            self.screen_height = screen_height
        
        logger.info(f"LocalMacOSEnv initialized with screen size: {self.screen_width}x{self.screen_height}")
        logger.info(f"Screenshot downsample factor: {self.downsample_factor}x")
        
# NOTE: translated comment
        pyautogui.FAILSAFE = True  # NOTE: translated comment
        pyautogui.PAUSE = 0.5  # NOTE: translated comment
        
# NOTE: translated comment
        self.env_id = "local_macos"
        self.env_url = None
        self.env_port = None
        
# NOTE: translated comment
        self.current_task_config = None
        
# NOTE: translated comment
        self._recording = False
        self._recording_thread: Optional[threading.Thread] = None
        self._video_frames = []
        self._video_writer = None
        self._fps = 10  # NOTE: translated comment
    
    def _capture_screenshot(self) -> bytes:
        """Translated docstring."""
# NOTE: translated comment
        screenshot = pyautogui.screenshot()
        
# NOTE: translated comment
        if self.downsample_factor > 1:
            original_width, original_height = screenshot.size
            new_width = original_width // self.downsample_factor
            new_height = original_height // self.downsample_factor
            
# NOTE: translated comment
            screenshot = screenshot.resize((new_width, new_height), Image.LANCZOS)
            
            logger.debug(f"Screenshot downsampled from {original_width}x{original_height} to {new_width}x{new_height}")
        
# NOTE: translated comment
        buffer = BytesIO()
        screenshot.save(buffer, format="PNG")
        screenshot_bytes = buffer.getvalue()
        
        return screenshot_bytes
    
    def reset(self, task_config: Dict[str, Any]) -> Dict[str, Any]:
        """Reset environment state and return initial observation."""
        logger.info("Resetting LocalMacOSEnv...")
        self.current_task_config = task_config
        
# NOTE: translated comment
        time.sleep(1)
        
# NOTE: translated comment
        screenshot_bytes = self._capture_screenshot()
        
        obs = {
            "screenshot": screenshot_bytes,
            "accessibility_tree": None,  # NOTE: translated comment
        }
        
        logger.info("LocalMacOSEnv reset complete")
        return obs
    
    def step(self, action: str, pause: float = 0.5) -> Tuple[Dict[str, Any], float, bool, Dict[str, Any]]:
        """Execute an action and return (observation, reward, done, info)."""
        logger.info(f"Executing action: {action}")
        
        done = False
        reward = 0.0
        info = {}
        
        try:
# NOTE: translated comment
            if action == "DONE":
                logger.info("Task marked as DONE")
                done = True
                reward = 1.0
                info["termination"] = "success"
            elif action == "FAIL":
                logger.info("Task marked as FAIL")
                done = True
                reward = 0.0
                info["termination"] = "failure"
            elif action == "WAIT":
                logger.info("Waiting...")
                time.sleep(2)
            else:
# NOTE: translated comment
# NOTE: translated comment
                is_screenshot_to_clipboard = (
                    "keyDown('command')" in action and
                    "keyDown('control')" in action and
                    "keyDown('shift')" in action and
                    ("keyDown('3')" in action or "press('3')" in action)
                )
                
                if is_screenshot_to_clipboard:
                    logger.info("Detected screenshot to clipboard command, using native screencapture")
                    import subprocess
                    try:
# NOTE: translated comment
# NOTE: translated comment
                        subprocess.run(['screencapture', '-c'], check=True)
                        logger.info("Screenshot captured to clipboard using screencapture")
                    except subprocess.CalledProcessError as e:
                        logger.error(f"screencapture command failed: {e}")
# NOTE: translated comment
                        safe_globals = {
                            "pyautogui": pyautogui,
                            "time": time,
                        }
                        exec(action, safe_globals)
                else:
# NOTE: translated comment
# NOTE: translated comment
                    safe_globals = {
                        "pyautogui": pyautogui,
                        "time": time,
                    }
                    exec(action, safe_globals)
                    logger.info("Action executed successfully")
            
# NOTE: translated comment
            time.sleep(pause)
            
# NOTE: translated comment
            screenshot_bytes = self._capture_screenshot()
            
            obs = {
                "screenshot": screenshot_bytes,
                "accessibility_tree": None,
            }
            
            return obs, reward, done, info
            
        except Exception as e:
            logger.error(f"Error executing action: {e}")
            import traceback
            logger.error(traceback.format_exc())
            
# NOTE: translated comment
            try:
                screenshot_bytes = self._capture_screenshot()
                obs = {
                    "screenshot": screenshot_bytes,
                    "accessibility_tree": None,
                }
            except:
                obs = {
                    "screenshot": b"",
                    "accessibility_tree": None,
                }
            
            info["error"] = str(e)
            return obs, 0.0, False, info
    
    def evaluate(self) -> float:
        """Translated docstring."""
        logger.info("Evaluating task...")
# NOTE: translated comment
# NOTE: translated comment
        return 1.0
    
    def close(self):
        """Close the environment and clean up resources."""
        logger.info("Closing LocalMacOSEnv...")
        
# NOTE: translated comment
        if self._recording:
            logger.info("Stopping recording before closing...")
            self._recording = False
            if self._recording_thread:
                self._recording_thread.join(timeout=5)
        
        self.current_task_config = None
        self._video_frames = []
        logger.info("LocalMacOSEnv closed")
    
    def _recording_worker(self):
        """Recording worker that captures screen frames."""
        logger.info("Recording worker thread started")
        frame_interval = 1.0 / self._fps
        
        while self._recording:
            try:
                start_time = time.time()
                
# NOTE: translated comment
                screenshot = pyautogui.screenshot()
                
# NOTE: translated comment
                frame = np.array(screenshot)
# NOTE: translated comment
                if frame.shape[2] == 4:  # RGBA
                    frame = frame[:, :, :3]  # NOTE: translated comment
                frame = frame[:, :, ::-1]  # RGB -> BGR
                
                self._video_frames.append(frame)
                
# NOTE: translated comment
                elapsed = time.time() - start_time
                sleep_time = max(0, frame_interval - elapsed)
                if sleep_time > 0:
                    time.sleep(sleep_time)
                    
            except Exception as e:
                logger.error(f"Error capturing frame: {e}")
                break
        
        logger.info(f"Recording worker thread stopped, captured {len(self._video_frames)} frames")
    
    @property
    def controller(self):
        """Translated docstring."""
        class RecordingController:
            def __init__(self, env):
                self.env = env
            
            def start_recording(self):
                """Start screen recording."""
                if not self.env._recording:
                    logger.warning("No recording in progress")
                    return
                
                logger.info("Stopping screen recording...")
                self.env._recording = False
                
# NOTE: translated comment
                if self.env._recording_thread:
                    self.env._recording_thread.join(timeout=5)
                
# NOTE: translated comment
                if len(self.env._video_frames) == 0:
                    logger.warning("No frames captured, cannot save video")
                    return
                
                try:
                    import cv2
                    import os
                    
# NOTE: translated comment
                    height, width = self.env._video_frames[0].shape[:2]
                    
                    logger.info(
                        (
                            f"Saving video to {filename} ({width}x{height}, "
                            f"{len(self.env._video_frames)} frames, {self.env._fps} fps)"
                        )
                    )
                    
# NOTE: translated comment
                    codecs_to_try = [
                        ('avc1', 'H.264 (avc1)'),
                        ('H264', 'H.264 (H264)'),
                        ('X264', 'X264'),
                        ('XVID', 'Xvid'),
                        ('mp4v', 'MPEG-4'),
                    ]
                    
                    out = None
                    used_codec = None
                    
                    for codec, codec_name in codecs_to_try:
                        try:
                            logger.info(f"Trying codec: {codec_name}...")
                            fourcc = cv2.VideoWriter_fourcc(*codec)
                            test_out = cv2.VideoWriter(filename, fourcc, self.env._fps, (width, height))
                            
                            if test_out.isOpened():
# NOTE: translated comment
                                test_out.write(self.env._video_frames[0])
                                out = test_out
                                used_codec = codec_name
                                logger.info(f"Using codec: {codec_name}")
                                break
                            else:
                                test_out.release()
                        except Exception as e:
                            logger.debug(f"Codec {codec_name} not available: {e}")
                            continue
                    
                    if out is None:
                        logger.warning("All MP4 codecs failed, trying AVI with MJPG...")
# NOTE: translated comment
                        base, ext = os.path.splitext(filename)
                        filename = f"{base}.avi"
                        fourcc = cv2.VideoWriter_fourcc(*'MJPG')
                        out = cv2.VideoWriter(filename, fourcc, self.env._fps, (width, height))
                        used_codec = "Motion JPEG (AVI)"
                        
                        if not out.isOpened():
                            logger.error("All video codecs failed")
                            return
                    
# NOTE: translated comment
                    start_idx = 1 if used_codec and 'H.264' in used_codec or 'Xvid' in used_codec else 0
                    logger.info(f"Writing {len(self.env._video_frames)} frames...")
                    for i, frame in enumerate(self.env._video_frames[start_idx:], start=start_idx):
                        out.write(frame)
                        if (i + 1) % 50 == 0:
                            logger.info(f"Progress: {i + 1}/{len(self.env._video_frames)} frames")
                    
                    out.release()
                    
# NOTE: translated comment
                    if os.path.exists(filename):
                        file_size = os.path.getsize(filename)
                        logger.info(f"Video file created: {file_size / 1024 / 1024:.2f} MB")
                        
# NOTE: translated comment
                        cap = cv2.VideoCapture(filename)
                        if cap.isOpened():
                            video_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
                            logger.info(f"Video verification: {video_frames} frames readable")
                            cap.release()
                            logger.info(f" Video saved successfully to {filename} using {used_codec}")
                        else:
                            logger.warning(f" Video file created but cannot be opened for verification")
                            cap.release()
                    else:
                        logger.error("Video file was not created")
                    
                except ImportError:
                    logger.error("opencv-python is not installed. Please install it: pip install opencv-python")
                except Exception as e:
                    logger.error(f"Error saving video: {e}")
                    import traceback
                    logger.error(traceback.format_exc())
                finally:
# NOTE: translated comment
                    self.env._video_frames = []
        
        if not hasattr(self, '_controller'):
            self._controller = RecordingController(self)
        return self._controller
    
    def _get_obs(self) -> Dict[str, Any]:
        """Translated docstring."""
# NOTE: translated comment
        screenshot_bytes = self._capture_screenshot()
        
        return {
            "screenshot": screenshot_bytes,
            "accessibility_tree": None,
        }