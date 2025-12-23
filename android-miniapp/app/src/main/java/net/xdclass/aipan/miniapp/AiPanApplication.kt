package net.xdclass.aipan.miniapp

import android.app.Application
import net.xdclass.aipan.miniapp.data.repository.AuthRepository
import net.xdclass.aipan.miniapp.network.RetrofitClient

/**
 * 小滴课堂 AI云盘 - Android Mini App
 * Application类
 */
class AiPanApplication : Application() {

    companion object {
        lateinit var instance: AiPanApplication
            private set
    }

    override fun onCreate() {
        super.onCreate()
        instance = this
        
        // 初始化网络客户端
        RetrofitClient.init(this)
        
        // 初始化认证仓库
        AuthRepository.init(this)
    }
}