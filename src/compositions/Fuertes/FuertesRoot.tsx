import { Composition, Still } from "remotion";
import { ChannelAvatarES, ChannelBannerES } from "./Brand";
import { FuertesHook, HOOK_FRAMES } from "./Hook";

/** Spanish channel «Grietas de Oro»: own entry (src/fuertes-entry.ts), no network fonts. */
export const FuertesRoot = () => (
  <>
    <Composition id="FuertesHook" component={FuertesHook} width={1920} height={1080} fps={30} durationInFrames={HOOK_FRAMES} />
    <Still id="ChannelAvatarES" component={ChannelAvatarES} width={800} height={800} />
    <Still id="ChannelBannerES" component={ChannelBannerES} width={2560} height={1440} />
  </>
);
