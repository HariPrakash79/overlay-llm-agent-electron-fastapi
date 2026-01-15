# File: python/app/services/settings_manager.py
# Project: Tip Desktop Assistant
# Description: Thread-safe settings loader/writer that merges defaults, 
# enforces tip_cloud profile, and manages LLM profile CRUD.

# Copyright (C) 2025 Tencent. All rights reserved.
# License: Licensed under the License Terms of Youtu-Tip (see license at repository root).
# Warranty: Provided on an "AS IS" basis, without warranties or conditions of any kind.
# Modifications must retain this notice.

from __future__ import annotations

from pathlib import Path
from threading import RLock
from typing import Any, Dict, Type, TypeVar
import uuid

import structlog
from pydantic import BaseModel, ValidationError

from ..core.config import DEFAULT_SETTINGS_FILE, USER_SETTINGS_FILE, _get_env_bool
from ..core.settings import (
    Settings,
    DEFAULT_SETTINGS,
    ShortcutSettings,
    PathSettings,
    FeatureSettings,
    LLMProfile,
    TIP_CLOUD_PROFILE_ID,
    default_tip_cloud_profile,
)

TModel = TypeVar('TModel', bound=BaseModel)

logger = structlog.get_logger(__name__)


class SettingsManager:
    def __init__(
        self,
        default_path: Path | None = None,
        user_path: Path | None = None,
        force_override: bool | None = None,
        migrate_if_old: bool | None = None,
    ) -> None:
        self._default_path = default_path or DEFAULT_SETTINGS_FILE
        self._user_path = user_path or USER_SETTINGS_FILE
# If TIP_SETTINGS_OVERWRITE=1, force overwrite user settings with defaults.
        self._force_override = (
            force_override
            if force_override is not None
            else _get_env_bool('TIP_SETTINGS_OVERWRITE', False)
        )
# If TIP_SETTINGS_MIGRATE_IF_OLD is true, overwrite when user settings are missing/outdated.
        self._migrate_if_old = (
            migrate_if_old
            if migrate_if_old is not None
            else _get_env_bool('TIP_SETTINGS_MIGRATE_IF_OLD', True)
        )
# RLock keeps API access thread-safe across FastAPI and background tasks.
        self._lock = RLock()
        self._settings = self._load_settings()

    def _load_settings(self) -> Settings:
# NOTE: translated comment
        if not self._force_override and self._user_path.exists():
            try:
                settings = Settings.from_file(self._user_path)
                if not self._should_override_for_version(settings):
                    return self._ensure_tip_cloud(settings)
                logger.info(
                    "settings.load.override_old_version",
                    user_version=getattr(settings, "settingsVersion", None),
                    default_version=getattr(DEFAULT_SETTINGS, "settingsVersion", None),
                )
            except ValidationError as exc:
                logger.warning(
                    "settings.load.user_failed",
                    error=str(exc),
                    path=str(self._user_path),
                )
        if self._force_override:
            logger.info("settings.load.force_override", path=str(self._user_path))
# NOTE: translated comment
        settings = self._ensure_tip_cloud(Settings.from_file(self._default_path))
        self._write_settings_file(settings)
# NOTE: translated comment
        return settings

    def _parse_version(self, value: str | None) -> tuple[int, ...] | None:
        if not value:
            return None
        parts: list[int] = []
        for part in value.strip().split('.'):
            try:
                parts.append(int(part))
            except ValueError:
                return None
        if not parts:
            return None
        return tuple(parts)

    def _should_override_for_version(self, user_settings: Settings) -> bool:
# NOTE: translated comment
        if not self._migrate_if_old:
            return False
        default_version = self._parse_version(getattr(DEFAULT_SETTINGS, 'settingsVersion', ''))
        if default_version is None:
            return False
        user_version = self._parse_version(getattr(user_settings, 'settingsVersion', ''))
        return user_version is None or user_version < default_version

    def get_settings(self) -> Settings:
# NOTE: translated comment
        with self._lock:
            return self._settings.model_copy(deep=True)

    def save_settings(self, payload: Dict[str, Any]) -> Settings:
        with self._lock:
# NOTE: translated comment
            normalized = self._normalize_payload(payload)
            updated = self._settings.model_copy(update=normalized)
            updated = self._ensure_tip_cloud(updated)
            self._settings = updated
            self._write_settings_file(updated)
            return updated

    def reset_to_default(self) -> Settings:
# NOTE: translated comment
        with self._lock:
            self._settings = self._ensure_tip_cloud(Settings.from_file(self._default_path))
            self._write_settings_file(self._settings)
            return self._settings

    def list_llm_profiles(self) -> list[LLMProfile]:
# NOTE: translated comment
        with self._lock:
            return [profile.model_copy(deep=True) for profile in self._settings.llmProfiles]

    def add_llm_profile(self, payload: Dict[str, Any]) -> LLMProfile:
        provider = (payload.get('provider') or '').strip()
        if provider == 'tip_cloud':
            raise ValueError('Cannot add tip_cloud profile')
        with self._lock:
# NOTE: translated comment
            profile_id = (payload.get('id') or uuid.uuid4().hex).strip() or uuid.uuid4().hex
            if any(profile.id == profile_id for profile in self._settings.llmProfiles):
                raise ValueError('Profile ID already exists')
            data = dict(payload)
            data['id'] = profile_id
            data['isLocked'] = False
            if not data.get('name'):
                data['name'] = profile_id
            profile = LLMProfile.model_validate(data)
# NOTE: translated comment
            profiles = list(self._settings.llmProfiles) + [profile]
            self._settings = self._ensure_tip_cloud(self._settings.model_copy(update={'llmProfiles': profiles}))
            self._write_settings_file(self._settings)
            return profile.model_copy(deep=True)

    def update_llm_profile(self, profile_id: str, patch: Dict[str, Any]) -> LLMProfile:
        with self._lock:
            profiles = list(self._settings.llmProfiles)
            for idx, profile in enumerate(profiles):
                if profile.id != profile_id:
                    continue
                if profile.isLocked or profile.provider == 'tip_cloud':
                    raise ValueError('tip_cloud profile cannot be modified')
                payload = dict(patch)
                if payload.get('provider') == 'tip_cloud':
                    raise ValueError('tip_cloud profile cannot be used for custom profiles')
                updated = profile.model_copy(update=payload)
                profiles[idx] = updated
                self._settings = self._ensure_tip_cloud(self._settings.model_copy(update={'llmProfiles': profiles}))
                self._write_settings_file(self._settings)
                return updated.model_copy(deep=True)
        raise KeyError(profile_id)

    def delete_llm_profile(self, profile_id: str) -> None:
        with self._lock:
            profiles = list(self._settings.llmProfiles)
            target = None
            for profile in profiles:
                if profile.id == profile_id:
                    target = profile
                    break
            if target is None:
                raise KeyError(profile_id)
            if target.isLocked or target.provider == 'tip_cloud':
                raise ValueError('tip_cloud profile cannot be deleted')
            profiles = [profile for profile in profiles if profile.id != profile_id]
            active_id = self._settings.llmActiveId
            if active_id == profile_id:
                active_id = TIP_CLOUD_PROFILE_ID
# NOTE: translated comment
            self._settings = self._ensure_tip_cloud(
                self._settings.model_copy(update={'llmProfiles': profiles, 'llmActiveId': active_id})
            )
            self._write_settings_file(self._settings)

    def set_active_llm(self, profile_id: str) -> LLMProfile:
        with self._lock:
            for profile in self._settings.llmProfiles:
                if profile.id == profile_id:
# NOTE: translated comment
                    self._settings = self._settings.model_copy(update={'llmActiveId': profile_id})
                    self._settings = self._ensure_tip_cloud(self._settings)
                    self._write_settings_file(self._settings)
                    return profile.model_copy(deep=True)
        raise KeyError(profile_id)

    def _normalize_payload(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        normalized = dict(payload)
# NOTE: translated comment
        if 'llmProfiles' in normalized and isinstance(normalized['llmProfiles'], list):
            normalized['llmProfiles'] = [LLMProfile.model_validate(item) for item in normalized['llmProfiles']]
        if 'shortcuts' in normalized and isinstance(normalized['shortcuts'], dict):
            normalized['shortcuts'] = self._merge_model(
                self._settings.shortcuts,
                normalized['shortcuts'],
                ShortcutSettings,
            )
        if 'paths' in normalized and isinstance(normalized['paths'], dict):
            normalized['paths'] = self._merge_model(self._settings.paths, normalized['paths'], PathSettings)
        if 'features' in normalized and isinstance(normalized['features'], dict):
            normalized['features'] = self._merge_model(self._settings.features, normalized['features'], FeatureSettings)
        return normalized

    def _merge_model(self, current: BaseModel | None, patch: Dict[str, Any], model_type: Type[TModel]) -> TModel:
# NOTE: translated comment
        base = current.model_dump(mode='python') if current else {}
        base.update(patch)
        return model_type.model_validate(base)

    def _ensure_tip_cloud(self, settings: Settings) -> Settings:
# NOTE: translated comment
        profiles: list[LLMProfile] = []
        for item in settings.llmProfiles or []:
            if isinstance(item, LLMProfile):
                profiles.append(item)
            else:
                try:
                    profiles.append(LLMProfile.model_validate(item))
                except Exception:
                    logger.warning("settings.llm_profile.invalid", item=str(item))
# NOTE: translated comment
        tip_profile_index = None
        for idx, profile in enumerate(profiles):
            if profile.id == TIP_CLOUD_PROFILE_ID or profile.provider == 'tip_cloud':
                tip_profile_index = idx
                corrected = profile.model_copy(
                    update={
                        'id': TIP_CLOUD_PROFILE_ID,
                        'provider': 'tip_cloud',
                        'isLocked': True,
                        'baseUrl': profile.baseUrl or default_tip_cloud_profile().baseUrl,
                        'model': 'VLM',
                        'apiModel': 'VLM',
                        'openaiBaseUrl': '',
                        'openaiModel': '',
                    }
                )
                profiles[idx] = corrected
                break
        if tip_profile_index is None:
            profiles.append(default_tip_cloud_profile())
        active_id = settings.llmActiveId or TIP_CLOUD_PROFILE_ID
        if not any(profile.id == active_id for profile in profiles):
            active_id = TIP_CLOUD_PROFILE_ID
        vlm_id = getattr(settings, 'vlmActiveId', '').strip()
        if vlm_id and not any(profile.id == vlm_id for profile in profiles):
            vlm_id = ''
# NOTE: translated comment
        with_tip = settings.model_copy(
            update={'llmProfiles': profiles, 'llmActiveId': active_id, 'vlmActiveId': vlm_id}
        )
        return self._ensure_feature_flags(with_tip)

    def _ensure_feature_flags(self, settings: Settings) -> Settings:
        features = getattr(settings, 'features', None)
        if not isinstance(features, FeatureSettings):
            features = FeatureSettings()
        vlm_id = (getattr(settings, 'vlmActiveId', '') or '').strip()
        has_vlm = bool(vlm_id and any(profile.id == vlm_id for profile in getattr(settings, 'llmProfiles', [])))
        if not has_vlm:
            patched = features.model_copy(update={'visionEnabled': False, 'guiAgentEnabled': False})
            return settings.model_copy(update={'features': patched})
# NOTE: translated comment
        return settings.model_copy(update={'features': features})

    def _write_settings_file(self, settings: Settings) -> None:
        try:
            self._user_path.parent.mkdir(parents=True, exist_ok=True)
            self._user_path.write_text(settings.model_dump_json(indent=2), encoding='utf-8')
        except Exception as exc:  # pragma: no cover - best effort
# NOTE: translated comment
            logger.warning("settings.write_failed", error=str(exc), path=str(self._user_path))