package !!JAVA_ROOT_PROJECT_PACKAGE!!;

import net.fabricmc.api.ModInitializer;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

public class !!MAIN_ENTRYPOINT_CLASS_NAME!! implements ModInitializer {

    public static final Logger LOGGER = LoggerFactory.getLogger("!!MOD_ID!!");
    public static final String VERSION = /*$ mod_version*/ "!!MOD_VERSION!!";
    public static final String MINECRAFT = /*$ minecraft*/ !!VERSION_CONTROL_SYSTEM_VERSION!!;

    @Override
    public void onInitialize() {
        LOGGER.info("Hello, Fabric world!");
    }

}