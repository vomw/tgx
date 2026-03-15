package io.github.vomw.im.mediaview;

import io.github.vomw.im.mediaview.data.MediaStack;

public class MediaStackResult {
  public final MediaStack stack;
  public final boolean reverseMode;

  public MediaStackResult (MediaStack stack, boolean reverseMode) {
    this.stack = stack;
    this.reverseMode = reverseMode;
  }
}
