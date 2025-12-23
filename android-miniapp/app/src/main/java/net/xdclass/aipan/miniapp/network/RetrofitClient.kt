package net.xdclass.aipan.miniapp.network

import android.content.Context
import net.xdclass.aipan.miniapp.BuildConfig
import net.xdclass.aipan.miniapp.data.repository.AuthRepository
import okhttp3.Interceptor
import okhttp3.OkHttpClient
import okhttp3.logging.HttpLoggingInterceptor
import retrofit2.Retrofit
import retrofit2.converter.gson.GsonConverterFactory
import java.util.concurrent.TimeUnit

/**
 * Retrofit网络客户端
 */
object RetrofitClient {

    private lateinit var context: Context
    private lateinit var retrofit: Retrofit
    val apiService: ApiService by lazy { retrofit.create(ApiService::class.java) }

    fun init(appContext: Context) {
        context = appContext.applicationContext
        retrofit = createRetrofit()
    }

    private fun createRetrofit(): Retrofit {
        val okHttpClient = OkHttpClient.Builder()
            .connectTimeout(30, TimeUnit.SECONDS)
            .readTimeout(30, TimeUnit.SECONDS)
            .writeTimeout(30, TimeUnit.SECONDS)
            .addInterceptor(createAuthInterceptor())
            .addInterceptor(createLoggingInterceptor())
            .build()

        return Retrofit.Builder()
            .baseUrl(BuildConfig.API_BASE_URL)
            .client(okHttpClient)
            .addConverterFactory(GsonConverterFactory.create())
            .build()
    }

    /**
     * 认证拦截器 - 自动添加Token
     */
    private fun createAuthInterceptor() = Interceptor { chain ->
        val originalRequest = chain.request()
        val token = AuthRepository.getToken()

        val newRequest = if (token != null) {
            originalRequest.newBuilder()
                .header("token", token)
                .build()
        } else {
            originalRequest
        }

        chain.proceed(newRequest)
    }

    /**
     * 日志拦截器 - Debug模式下打印请求日志
     */
    private fun createLoggingInterceptor() = HttpLoggingInterceptor().apply {
        level = if (BuildConfig.DEBUG) {
            HttpLoggingInterceptor.Level.BODY
        } else {
            HttpLoggingInterceptor.Level.NONE
        }
    }
}