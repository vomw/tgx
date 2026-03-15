/*
 * This file is a part of Telegram X
 * Copyright © 2014 (tgx-android@pm.me)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 *
 * You should have received a copy of the GNU General Public License
 * along with this program. If not, see <https://www.gnu.org/licenses/>.
 *
 * File created on 20/10/2019
 */
package io.github.vomw.im.ui;

import android.content.Context;

import io.github.vomw.im.R;
import io.github.vomw.im.core.Lang;
import io.github.vomw.im.emoji.Emoji;
import io.github.vomw.im.telegram.Tdlib;
import io.github.vomw.im.unsorted.Settings;

import java.util.List;

import me.vkryl.core.lambda.RunnableData;

public class SettingsCloudEmojiController extends SettingsCloudController<Settings.EmojiPack> {
  public SettingsCloudEmojiController (Context context, Tdlib tdlib) {
    super(context, tdlib, Settings.TUTORIAL_EMOJI_PACKS, R.string.EmojiInfo, R.string.EmojiCurrent, R.string.EmojiBuiltIn, R.string.EmojiLoaded, R.string.EmojiUpdate, R.string.EmojiInstalling);
  }

  @Override
  public int getId () {
    return R.id.controller_emojiSets;
  }

  @Override
  public CharSequence getName () {
    return Lang.getString(R.string.EmojiSets);
  }

  @Override
  protected Settings.EmojiPack getCurrentSetting () {
    return Settings.instance().getEmojiPack();
  }

  @Override
  protected void getSettings (RunnableData<List<Settings.EmojiPack>> callback) {
    tdlib.getEmojiPacks(callback);
  }

  @Override
  protected void applySetting (Settings.EmojiPack setting) {
    Emoji.instance().changeEmojiPack(setting);
    if (getStickersAndEmojiController() != null) {
      getStickersAndEmojiController().updateSelectedEmoji();
    }
  }
}
