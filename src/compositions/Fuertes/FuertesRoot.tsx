import { Composition, Still } from "remotion";
import { ChannelAvatarES, ChannelBannerES } from "./Brand";
import { EllaAvatar, EllaBanner, EllaThumb } from "../Ella/Brand";
import { EllaEp1Hook, EP1_HOOK_FRAMES } from "../Ella/Ep1Hook";
import { EllaEp1HookNocturnal, EP1N_HOOK_FRAMES } from "../Ella/Ep1HookNocturnal";
import { EllaEp1Part2, EP1_PART2_FRAMES } from "../Ella/Ep1Part2";
import { EllaEp1Part3, EP1_PART3_FRAMES } from "../Ella/Ep1Part3";
import { EllaEp1Part4, EP1_PART4_FRAMES } from "../Ella/Ep1Part4";
import { FuertesHook, HOOK_FRAMES } from "./Hook";

/** Spanish channel «Grietas de Oro»: own entry (src/fuertes-entry.ts), no network fonts. */
export const FuertesRoot = () => (
  <>
    <Composition id="FuertesHook" component={FuertesHook} width={1920} height={1080} fps={30} durationInFrames={HOOK_FRAMES} />
    <Still id="ChannelAvatarES" component={ChannelAvatarES} width={800} height={800} />
    <Still id="ChannelBannerES" component={ChannelBannerES} width={2560} height={1440} />
    <Still id="EllaThumb" component={EllaThumb} width={1280} height={720} />
    <Still id="EllaAvatar" component={EllaAvatar} width={800} height={800} />
    <Still id="EllaBanner" component={EllaBanner} width={2560} height={1440} />
    <Composition id="EllaEp1Hook" component={EllaEp1Hook} width={1920} height={1080} fps={30} durationInFrames={EP1_HOOK_FRAMES} />
    <Composition id="EllaEp1HookNocturnal" component={EllaEp1HookNocturnal} width={1920} height={1080} fps={30} durationInFrames={EP1N_HOOK_FRAMES} />
    <Composition id="EllaEp1Part2" component={EllaEp1Part2} width={1920} height={1080} fps={30} durationInFrames={EP1_PART2_FRAMES} />
    <Composition id="EllaEp1Part3" component={EllaEp1Part3} width={1920} height={1080} fps={30} durationInFrames={EP1_PART3_FRAMES} />
    <Composition id="EllaEp1Part4" component={EllaEp1Part4} width={1920} height={1080} fps={30} durationInFrames={EP1_PART4_FRAMES} />
  </>
);
