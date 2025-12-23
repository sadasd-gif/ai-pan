package net.xdclass.aipan.miniapp.ui.splash

import android.annotation.SuppressLint
import android.content.Intent
import android.os.Bundle
import androidx.appcompat.app.AppCompatActivity
import androidx.lifecycle.lifecycleScope
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch
import net.xdclass.aipan.miniapp.databinding.ActivitySplashBinding
import net.xdclass.aipan.miniapp.data.repository.AuthRepository
import net.xdclass.aipan.miniapp.ui.auth.LoginActivity
import net.xdclass.aipan.miniapp.ui.main.MainActivity

/**
 * 启动页
 */
@SuppressLint("CustomSplashScreen")
class SplashActivity : AppCompatActivity() {

    private lateinit var binding: ActivitySplashBinding

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        binding = ActivitySplashBinding.inflate(layoutInflater)
        setContentView(binding.root)

        lifecycleScope.launch {
            delay(1500) // 显示1.5秒启动页
            
            val isLoggedIn = AuthRepository.isLoggedIn()
            val intent = if (isLoggedIn) {
                Intent(this@SplashActivity, MainActivity::class.java)
            } else {
                Intent(this@SplashActivity, LoginActivity::class.java)
            }
            
            startActivity(intent)
            finish()
        }
    }
}