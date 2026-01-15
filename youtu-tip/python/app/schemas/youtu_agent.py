# File: python/app/schemas/youtu_agent.py
# Project: Tip Desktop Assistant
# Description: Pydantic payloads for Youtu-Agent run, stream, and reload APIs.

# Copyright (C) 2025 Tencent. All rights reserved.
# License: Licensed under the License Terms of Youtu-Tip (see license at repository root).
# Warranty: Provided on an "AS IS" basis, without warranties or conditions of any kind.
# Modifications must retain this notice.

from __future__ import annotations

from typing import Optional

from pydantic import BaseModel, Field


class YoutuAgentRunRequest(BaseModel):
    prompt: str = Field(..., description='User prompt or instruction')
    prompt: str = Field(..., description='User prompt or instruction')
    prompt: str = Field(..., description='User prompt or instruction')


class YoutuAgentRunResponse(BaseModel):
    output: str
    session_id: Optional[str] = None
    provider: Optional[str] = None


class YoutuAgentReloadResponse(BaseModel):
    status: str = Field(default="reloaded")
    config: Optional[str] = None
    provider: Optional[str] = None